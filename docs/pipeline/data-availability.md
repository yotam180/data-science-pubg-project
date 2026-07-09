# Data Availability

What we can get, what we plan to get, what we could get later, and what is simply unavailable.

---

## What We CAN Get (API access confirmed)

All of this is accessible with our standard developer API key. No elevated permissions needed.

### Via API (rate-limited, 10 req/min)

| Endpoint | What it returns | Cost |
|----------|----------------|------|
| `GET /shards/steam/samples` | ~513 random match IDs per call, 14-day window | 1 req |
| `GET /shards/steam/matches/{id}` | Match metadata + per-player aggregate stats + telemetry URL | 1 req each |
| `GET /shards/steam/players/{accountId}` | Player's recent match history (match IDs by game mode) | 1 req each |
| `GET /shards/steam/players/{accountId}/seasons/lifetime` | Career aggregate stats | 1 req each |

### Via Telemetry CDN (free, no auth, no rate limit)

Each match has a `~15MB` JSON file on a public CDN containing ~26,000 raw game events. This does **not** count against the 10 req/min limit and can be downloaded in parallel.

Confirmed available event types:

| Event | Count/match | Key fields |
|-------|-------------|------------|
| `LogMatchStart` | 1 | All 100 players: name, accountId, teamId, starting location, type (user/bot) |
| `LogMatchEnd` | 1 | All players' final placement, final location, final loadout |
| `LogPlayerPosition` | ~7,000 | Per-player: accountId, x/y/z, health, isDBNO, isInBlueZone, numAlivePlayers |
| `LogPlayerMakeGroggy` | ~76 | Attacker + victim: accountId, location, weapon, distance; `dBNOId` |
| `LogPlayerRevive` | ~4 | Reviver + victim: accountId, location; same `dBNOId` linking to the knock |
| `LogPlayerKillV2` | ~97 | Full kill chain: dBNOMaker, finisher, killer (can differ); `dBNOId`; assists list |
| `LogPlayerTakeDamage` | ~4,200 | Every damage instance: attacker, victim, locations, damage amount, weapon |
| `LogPlayerAttack` | ~1,300 | Shots fired: attacker, weapon, location |
| `LogHeal` | ~5,200 | Who healed themselves, where |
| `LogGameStatePeriodic` | ~135 | Zone state every ~10s: safe zone position + radius, poison zone, red zone |
| `LogPhaseChange` | ~11 | Phase number + list of accountIds currently inside the safe zone |
| `LogSpecialZoneInCharacters` | ~231 | Who is inside named map zones (Stalber, Gatka, etc.) |
| `LogItemPickup / Drop / Use` | ~1,400 | Loot behavior, item sharing (potential pro-social signal) |
| `LogVehicleRide / Leave` | ~170 | Vehicle use, position |
| `LogParachuteLanding` | ~200 | Drop location — useful for measuring initial proximity |

**Coordinate system:** Unreal Engine centimeters. Divide by 100 for meters. Map is 8km × 8km.

**dBNOId chain:** `LogPlayerMakeGroggy` emits a `dBNOId`. Either `LogPlayerRevive` OR `LogPlayerKillV2` will reference the same `dBNOId`, letting you cleanly reconstruct every knock episode: who was knocked → was it revived or not → how long did the window last.

**Filtering note:** The samples endpoint returns all match types. Each match response includes `matchType`. Filter on `matchType == "official"` (normal matchmaking) and `type == "user"` (not `"user_ai"` bots) to keep only real-player events. In our tested `airoyale` match there were 8 real players and 92 bots; official matches have far higher real-player density.

---

## What We DO Get (our planned collection pipeline)

From each match, we extract and store:

**From match metadata (API call):**
- matchId, matchType, mapName, gameMode, duration, createdAt

**From `LogMatchStart`:**
- Full player roster: accountId → name, teamId, type, starting position
- Distinguishes real players from bots before we even process events

**From knock/revive/kill events:**
- Every DBNO episode with positions of all parties
- Whether the knocked player was revived (and by whom, where, how quickly) or killed
- Attacker's position at the moment of the knock

**From `LogPlayerPosition`:**
- Timestamped position stream for every player throughout the match
- Used to reconstruct "who was within N meters of event X at time T" by interpolating the nearest position snapshot

**From `LogGameStatePeriodic` + `LogPhaseChange`:**
- Zone state at any point in time
- Whether players were under zone pressure during a knock (potential confounder: maybe nobody revived because they were all running from the zone)

**What this lets us compute:**
- For every knock of a real player: how many real teammates were within radius R at time T?
- Was the knocked player revived?
- Time-to-revive (from knock to revive, in seconds)
- Zone pressure at the moment of the knock
- Team size still alive at time of knock

These are the inputs to the bystander effect model.

---

## What We Don't Have Yet (could collect in Phase 2)

These require extra API calls beyond the core match+telemetry pipeline. They're deferred because they're not needed to establish whether the bystander effect exists — they're for robustness, controls, and enrichment.

### Player skill / experience level
**Source:** `GET /players/{accountId}/seasons/lifetime`  
**Cost:** 1 req per unique player across all collected matches  
**Why useful:** Experienced players may revive more reliably regardless of bystander count. Controls for individual skill.  
**When to get it:** After Phase 1 collection is done. We'll have a list of all unique accountIds and can batch-fetch lifetime stats. ~1 player per 6 seconds = thousands of players per hour.

### Cross-match player history
**Source:** `GET /players/{accountId}` → recent match IDs per game mode  
**Cost:** 1 req per player  
**Why useful:** Lets us link the same player across multiple matches collected in Phase 1. Enables within-player longitudinal analysis: does a player's revive rate change after being in matches with many bystanders who didn't help?  
**When to get it:** Phase 2, once we know which players appear frequently enough in our dataset to be worth tracking.

### Match-level player list without fetching full telemetry
Not directly available — you can't get the roster of a match without either fetching the full match response or parsing telemetry. The match API response does include participants, but that's the same call we're already making.

---

## What We Can't Have

These are structural gaps — no API endpoint exists, or it's fundamentally unobservable.

### Voice / text communication
Not captured anywhere. This is a significant confound: a teammate might not revive because nobody called it out, not because of diffusion of responsibility. There is no workaround. We have to treat this as unobserved noise.

### Premade squad vs. random matchmaking
PUBG doesn't expose whether players queued together or were matched with strangers. Real friends in a squad are far more likely to coordinate revives than strangers. **Proxy available:** players who appear together across multiple collected matches likely know each other — this is a weak signal but the best we have.

### Visual field / line-of-sight
The telemetry gives us positions but not facing direction or what players could actually see. A bystander 80m away behind a wall might not have seen the knock at all. We can compute approximate line-of-sight with map geometry, but the map obstacle data isn't in the API. **Proxy available:** distance is still a reasonable approximation — players very far away likely didn't see the event.

### Whether a player saw the knock happen
Related to above. In the real bystander effect, awareness of the event is a prerequisite. We can only infer awareness from proximity and whether there was active combat in the area. This is one of the core limitations of an observational design.

### Player identity / survey data
We can't link accountIds to real people, demographics, or self-report measures. The PUBG API gives behavioral data only. We can't run mediation analyses through perceived social norms or felt responsibility.

### Reason for not reviving
We can observe that a revive didn't happen. We can't know why: was the teammate already dead, being suppressed, looting, unaware? Zone pressure and health state are partial proxies but the decision process is a black box.

---

## Throughput Reality Check

**Rate limit:** 10 API requests/minute (match metadata calls only — telemetry CDN is unlimited).

| Step | Rate | Notes |
|------|------|-------|
| Samples calls | up to 10/min, but each gives ~513 IDs | call once per date window to seed the queue; diminishing returns on repeating the same window |
| Match metadata calls | 10/min = 600/hour | this is the binding constraint |
| Official squad filter | ~35-40% pass rate | →~240 usable matches/hour |
| Telemetry downloads | parallel, no limit | ~15MB each; run in thread pool alongside match API calls |

**With 1 key:** ~240 telemetry files/hour. The 14-day samples window contains an unknown number of unique matches (PUBG plays ~millions/day; the samples endpoint gives a random draw). In practice, repeatedly calling samples for the same window returns fresh random draws with increasing overlap — probably useful for 5-10 calls per date before the marginal yield drops sharply.

**With N keys:** throughput scales linearly. Each key runs its own match-API budget independently. Telemetry downloads are shared and still not the bottleneck.

**True bottleneck:** The match metadata API at 10 req/min per key, not telemetry and not samples.
