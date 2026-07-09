# PUBG API Research

## Overview

- **Base URL:** `https://api.pubg.com/shards/{shard}/`
- **Shard used:** `steam` (PC Steam players)
- **Authentication:** Bearer token in `Authorization` header + `Accept: application/vnd.api+json`
- **Rate Limits:** 10 requests/minute (enforced by API; telemetry CDN downloads do NOT count)
- **Documentation:** https://documentation.pubg.com/en/introduction.html
- **API key location:** `.env` → `PUBG_API_KEY`

**Total API requests used in this research session: 2** (1 samples, 1 match)

---

## What Ron's thesis did (and what we're doing differently)

Ron's pipeline used three endpoints:
1. **Samples** → get match IDs
2. **Match** → get per-player aggregate stats (kills, revives, assists, etc.)
3. **Lifetime stats** → per-player career summaries

He collected ~600k matches and ~21k new players for aggregate, match-level behavior.

**What we need that Ron didn't use: TELEMETRY** — raw event-by-event data within each match, including exact (x, y, z) positions of all players at the time of each event. This is the only source that lets us reconstruct "who was nearby when event X occurred."

---

## API Endpoints

### 1. Samples — `GET /shards/steam/samples`

Returns ~500 random match IDs from a given time window. This is the discovery entry point.

**Query Parameters:**
| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `filter[createdAt-start]` | ISO8601 | Start of time window | `2026-06-28T00:00:00Z` |

**Response:** ✅ Confirmed working
```json
{
  "data": {
    "relationships": {
      "matches": {
        "data": [
          {"type": "match", "id": "592e8246-405a-4449-b643-2e0c0a96d820"},
          ...
        ]
      }
    }
  }
}
```
- Returns ~513 match IDs per call
- Only 14 days of history available
- **Rate budget:** 1 request per sampling date needed

---

### 2. Match — `GET /shards/steam/matches/{matchId}`

Returns match metadata + per-player aggregate stats + a telemetry URL.

**Response:** ✅ Confirmed working
```json
{
  "data": {
    "attributes": {
      "mapName": "Baltic_Main",
      "gameMode": "squad",
      "matchType": "airoyale",
      "duration": 1446,
      "createdAt": "2026-06-28T23:37:04Z",
      "isCustomMatch": false
    }
  },
  "included": [
    {"type": "participant", ...},   // 100 per match
    {"type": "roster", ...},        // ~25 teams per match
    {"type": "asset", "attributes": {"name": "telemetry", "URL": "https://telemetry-cdn.pubg.com/..."}}
  ]
}
```

**Participant stats fields** (from Ron's appendix + confirmed in API):
`DBNOs, assists, boosts, damageDealt, deathType, headshotKills, heals, killPlace, killStreaks, kills, longestKill, name, playerId, revives, rideDistance, roadKills, swimDistance, teamKills, timeSurvived, vehicleDestroys, walkDistance, weaponsAcquired, winPlace`

**Roster fields:** `won, rank, teamId`

**⚠️ CRITICAL — matchType discrimination:**
- `airoyale` = AI Royal mode → 8 real players + 92 bots (accounts starting with `ai.`)
- `official` = normal matchmaking → mostly real players
- For bystander effect analysis, filter for `official` matches or filter events by `type == "user"` (not `"user_ai"`)

---

### 3. Telemetry — `GET {URL from asset}`

**No API key needed — served from public CDN.** Does not count against rate limits.

URL pattern: `https://telemetry-cdn.pubg.com/bluehole-pubg/steam/{year}/{month}/{day}/{hour}/{minute}/{uuid}-telemetry.json`

**Confirmed working:** Returns a JSON array of ~26k events per match, ~15MB per file.

---

## Telemetry Events (Critical for Bystander Effect)

All events share:
- `_T` — event type string
- `_D` — ISO8601 timestamp
- `common.isGame` — 0 = lobby/pregame, 1 = active game, 0.1 = warm-up

### Event types and counts (from a real squad match, 1446s duration):

| Event Type | Count | Relevance |
|------------|-------|-----------|
| `LogPlayerPosition` | 6,974 | ⭐⭐⭐ Core — tracks all player positions |
| `LogHeal` | 5,241 | Pro-social indicator (healing self) |
| `LogPlayerTakeDamage` | 4,188 | Combat tracking |
| `LogItemEquip` | 1,403 | Inventory state |
| `LogPlayerAttack` | 1,301 | Shots fired |
| `LogItemUnequip` | 1,074 | Inventory state |
| `LogItemDrop` | 562 | Possible pro-social (dropping for teammate) |
| `LogObjectInteraction` | 561 | Zone interactions |
| `LogItemPickup` | 535 | Loot events |
| `LogSpecialZoneInCharacters` | 231 | Who is inside special zones |
| `LogGameStatePeriodic` | 135 | Zone state every ~10s |
| `LogPlayerKillV2` | 97 | ⭐⭐⭐ Kill events with full positions |
| `LogPlayerMakeGroggy` | 76 | ⭐⭐⭐ Knock events with full positions |
| `LogPhaseChange` | 11 | Zone phase transitions |
| `LogPlayerRevive` | 4 | ⭐⭐⭐ Revive events with positions |
| `LogMatchDefinition` | 1 | Match ID |
| `LogMatchStart` | 1 | ⭐ All players' starting positions |
| `LogMatchEnd` | 1 | ⭐ All players' final positions + final weapons |

---

## Key Event Schemas (Confirmed from Real Data)

### LogPlayerPosition
Logs a single player's position. Sampling is **irregular** (event-driven, not fixed-rate). Observed gaps between consecutive position events range from 0.001s to 3.55s, clustering around 0.1–0.5s.

```json
{
  "_T": "LogPlayerPosition",
  "character": {
    "name": "Dousurgery19",
    "teamId": 200,
    "health": 100,
    "location": {"x": 796161.625, "y": 20547.025, "z": 530.36},
    "accountId": "ai.345",
    "isInBlueZone": false,
    "isInRedZone": false,
    "inSpecialZone": "None",
    "isInVehicle": false,
    "zone": [],
    "type": "user_ai",
    "isDBNO": false
  },
  "numAlivePlayers": 3,
  "elapsedTime": 0,
  "_D": "2026-06-28T23:36:04.886Z"
}
```
**Key insight for bystander effect:** To find who was "nearby" during event X, you interpolate each player's last-known position from `LogPlayerPosition` events at the timestamp of X.

**Coordinate system:** Unreal Engine cm (divide by 100 for meters). Map is 8km × 8km, so values range 0–800,000.

---

### LogPlayerMakeGroggy ⭐ (Knock / DBNO)
Fired when a player is knocked down (DBNO — Down But Not Out). This is when a teammate can revive them.

```json
{
  "_T": "LogPlayerMakeGroggy",
  "attackId": 1644171400,
  "attacker": {
    "name": "Kongq1_", "teamId": 4,
    "location": {"x": 424980.6875, "y": 295880.375, "z": 1481.53},
    "accountId": "account.73dc6d9611a74b9481f7bf9354c8632d",
    "type": "user"
  },
  "victim": {
    "name": "Acriminals_", "teamId": 207,
    "location": {"x": 425366.65, "y": 295951.96, "z": 1484.90},
    "accountId": "ai.316",
    "isDBNO": true,
    "type": "user_ai"
  },
  "dBNOId": 1023410176,
  "damageReason": "TorsoShot",
  "damageTypeCategory": "Damage_Gun",
  "damageCauserName": "WeapSaiga12_C",
  "distance": 392.57,
  "_D": "2026-06-28T23:38:38.135Z"
}
```

---

### LogPlayerKillV2 ⭐ (Final Kill)
Full kill event with killer, victim, and finisher (can differ). Includes the `dBNOId` linking back to the knock that preceded this kill.

```json
{
  "_T": "LogPlayerKillV2",
  "attackId": 1644171405,
  "dBNOId": 1023410176,
  "victim": {
    "name": "Acriminals_", "teamId": 207,
    "location": {"x": 425370.21875, "y": 295947.9375, "z": 1484.90},
    "accountId": "ai.316", "type": "user_ai", "isDBNO": true
  },
  "dBNOMaker": {
    "name": "Kongq1_", "teamId": 4,
    "location": {"x": 425246.5625, "y": 295898.15625, "z": 1484.89},
    "accountId": "account.73dc6d9611a74b9481f7bf9354c8632d"
  },
  "dBNODamageInfo": {"damageReason": "TorsoShot", "distance": 392.57},
  "finisher": {...},
  "finishDamageInfo": {"damageReason": "HeadShot", "distance": 133.30},
  "killer": {...},
  "killerDamageInfo": {...},
  "assists_AccountId": [],
  "teamKillers_AccountId": [],
  "isSuicide": false,
  "_D": "2026-06-28T23:38:45.113Z"
}
```

---

### LogPlayerRevive ⭐ (Revive)
The key pro-social action. Fires when a teammate completes a revive.

```json
{
  "_T": "LogPlayerRevive",
  "reviver": {
    "name": "Fynnyshdang", "teamId": 202,
    "location": {"x": 512446.6875, "y": 171535.015625, "z": 8683.87},
    "accountId": "ai.336", "type": "user_ai"
  },
  "victim": {
    "name": "POPup0905", "teamId": 202,
    "health": 10,
    "location": {"x": 512389.46875, "y": 171560.40625, "z": 8681.33},
    "accountId": "ai.339", "type": "user_ai"
  },
  "dBNOId": 1409286144,
  "useTraumaBag": false,
  "_D": "2026-06-28T23:41:38.402Z"
}
```
**Key field:** `dBNOId` links this revive back to the exact `LogPlayerMakeGroggy` event — so we can trace: knock → (time window) → revive or no-revive.

---

### LogPlayerTakeDamage
Every damage instance. Includes attacker and victim positions.

```json
{
  "_T": "LogPlayerTakeDamage",
  "attackId": -1,
  "attacker": {"name": "...", "location": {...}, "accountId": "..."},
  "victim": {"name": "...", "location": {...}, "health": 100},
  "damageTypeCategory": "Damage_Instant_Fall",
  "damageReason": "NonSpecific",
  "damage": 62.92,
  "damageCauserName": "UltAIPawn_Base_Female_C"
}
```

---

### LogGameStatePeriodic
Fires every ~10s. Tracks the safe zone, poison zone, and red zone.

```json
{
  "_T": "LogGameStatePeriodic",
  "gameState": {
    "elapsedTime": 10,
    "numStartTeams": 27, "numAliveTeams": 27,
    "numJoinPlayers": 100, "numAlivePlayers": 100,
    "safetyZonePosition": {"x": 408000, "y": 408000, "z": 0},
    "safetyZoneRadius": 581999.125,
    "poisonGasWarningPosition": {"x": 0, "y": 0, "z": 0},
    "poisonGasWarningRadius": 0,
    "redZonePosition": {"x": 0, "y": 0, "z": 0},
    "redZoneRadius": 0
  }
}
```

---

### LogPhaseChange
Fires when the safe zone phase changes (phase 1 = first circle, etc.). Includes `playersInWhiteCircle` — the list of accountIds currently inside the safe zone.

```json
{
  "_T": "LogPhaseChange",
  "phase": 1,
  "playersInWhiteCircle": [
    "account.80fe042b5f3444629061e4c00154f8e0",
    "account.a4a80d8d51324e9a8201b24946643d15",
    ...
  ]
}
```

---

### LogMatchStart
Fires once at game start. Contains ALL 100 players' names, teamIds, accountIds, starting locations, and initial weapons. **This is how we build the player roster for the match.**

```json
{
  "_T": "LogMatchStart",
  "mapName": "Baltic_Main",
  "weatherId": "Clear",
  "characters": [
    {
      "character": {
        "name": "Kongq1_", "teamId": 4,
        "accountId": "account.73dc6d9611a74b9481f7bf9354c8632d",
        "location": {"x": 798019.8125, "y": 20820.87, "z": 530.36},
        "type": "user"
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    ...
  ]
}
```

---

### LogMatchEnd
Contains all 100 players' final positions, final placements (`ranking`, `individualRanking`), and final loadouts.

---

## Important Observations for Bystander Effect Design

### 1. AI Bots are distinguishable
- Real players: `accountId` starts with `account.`
- Bots: `accountId` starts with `ai.`
- `type` field: `"user"` (real) vs `"user_ai"` (bot)
- In `airoyale` matches: 8 real / 92 bots
- In `official` matches: likely ~30-70 real players (PUBG has been mixing in bots for years)
- **Filter strategy:** only analyze events where all relevant parties are `type == "user"`

### 2. Position data requires interpolation
`LogPlayerPosition` is not at fixed intervals. To answer "who was within 100m of the knocked player at time T," you need to:
1. Find the most recent position event for each player before time T
2. Optionally interpolate if the gap is large

### 3. The knock→revive window is trackable via dBNOId
`LogPlayerMakeGroggy` emits a `dBNOId`. The corresponding `LogPlayerRevive` (if it happens) references the same `dBNOId`. Unrevived knocks that result in death appear in `LogPlayerKillV2` with the same `dBNOId`. This lets you reconstruct every DBNO episode cleanly.

### 4. Telemetry is on public CDN — free to download
Only the 2 API calls to get the samples and match endpoints cost rate-budget. The actual ~15MB telemetry JSON is a plain HTTPS download with no auth.

### 5. `LogSpecialZoneInCharacters` tracks zone occupancy
Keys: `zoneInfo`, `charactersInZone`, `common`, `_D`. Fires ~231 times per match. Can tell you which named zones (Stalber, Gatka, etc.) players are in.

---

## Data Collection Strategy

### Entry points (two options, can combine):

**Option A: Via Samples (broad, random)**
- 1 API call → ~513 match IDs per day
- Filter for `matchType == "official"` or `"ranked"`
- Good for getting a large representative sample

**Option B: Via Player → Match history**
- Look up a player → get their recent match IDs
- `GET /shards/steam/players/{accountId}` or `GET /shards/steam/players?filter[playerNames]={name}`
- Useful if you want to track specific players over time

### Pipeline per match:
1. API call: `GET /shards/steam/samples` → ~513 match IDs (1 req)
2. API call: `GET /shards/steam/matches/{matchId}` → metadata + telemetry URL (1 req each)
3. CDN download: `GET {telemetryUrl}` → ~15MB events JSON (**free, no rate limit**)

**At 10 req/min:** 1 sample call + 9 match calls/min → ~9 telemetry files/min. Per hour: ~540 matches.

---

## Recommendations for Bystander Effect Study

### Core data to collect per match:
1. **Roster** (from `LogMatchStart`): accountId, name, teamId, type (user vs bot)
2. **All knock events** (`LogPlayerMakeGroggy`): timestamp, victim accountId, victim position, dBNOId
3. **All revive events** (`LogPlayerRevive`): timestamp, reviver accountId, victim accountId, dBNOId
4. **All kill events** (`LogPlayerKillV2`): timestamp, dBNOId (links knock to final outcome)
5. **Position snapshots** (`LogPlayerPosition`): timestamp, accountId, x, y, z, health, isDBNO

### Bystander variable computation:
For each `LogPlayerMakeGroggy` event at time T at position P:
- Take all `LogPlayerPosition` events within ±N seconds of T
- For each alive real player (type=user), interpolate their position at time T
- Compute 3D Euclidean distance from P (divide coords by 100 for meters)
- Players within threshold D meters = "bystanders"
- Split into: same-team bystanders (potential helpers) vs enemy bystanders

### Match type filtering:
- Prefer `official` matchType over `airoyale`
- Prefer `squad` gameMode (4-player teams, more revive dynamics)
- Consider filtering to squad games with ≥10 real players (to have enough social context)

### Required permissions: ✅ No elevated permissions needed
All used endpoints are accessible with a standard developer API key.

### Sync approach:
Samples endpoint returns 14 days of history max → no incremental sync, just daily pulls.

---

## Endpoints NOT explored (low priority for this study)

| Endpoint | Purpose | Needed? |
|----------|---------|---------|
| `GET /players/{id}/seasons/{seasonId}` | Season stats | No |
| `GET /players/{id}/seasons/lifetime` | Lifetime aggregate stats | Only if tracking players across games |
| `GET /seasons` | List available seasons | No |
| `GET /leaderboards/{seasonId}/{gameMode}` | Top players | No |
| `GET /tournaments` | Esports tournament data | No |
