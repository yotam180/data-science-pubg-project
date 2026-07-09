# PUBG Game Mechanics — Researcher's Primer

Background knowledge needed to interpret the telemetry data. Written for someone who
has not played the game.

---

## Core loop

100 players parachute onto a large map (~8 km × 8 km). Everyone starts with nothing.
Players scavenge buildings for weapons, armour, and healing items, then fight until one
player or team remains alive. A typical match lasts ~25 minutes.

**The shrinking zone.** A circular "safe zone" shrinks over the course of the match,
forcing survivors toward a common centre. Players caught outside the zone take continuous
damage ("blue zone" / poison gas). This mechanic prevents players from hiding indefinitely
and ensures the match ends in a reasonable time. The zone state is logged every ~10 s in
`LogGameStatePeriodic`.

---

## Squad mode

Our dataset is exclusively squad matches. Players form teams of up to 4. With 100
players, a match has roughly 25 squads. A team is eliminated when every member is dead.
The last surviving team wins.

Teams are matched randomly by the game's matchmaking unless players queue together as a
premade group. We cannot directly observe whether a squad is premade or strangers from
the telemetry alone (see `docs/analysis/bystander-effect-research-guide.md` for proxy
approaches).

---

## The DBNO mechanic — the heart of this study

In squad mode, lethal damage does not kill a player outright. Instead the player enters
a **DBNO state** (Down But Not Out, also called "groggy" or "crawling"):

- Health drops to 0; the player collapses and can only crawl slowly.
- A **bleed-out timer** (~90 seconds) begins. When it expires, the player dies.
- **Teammates can revive**: any alive squadmate can approach and hold an interaction
  (~5 s animation) to bring the DBNO player back to ~10 % health. A Trauma Bag speeds
  this up.
- **Enemies can finish**: an enemy nearby can execute a DBNO player instantly.

This mechanic is absent when a player is the **last alive member of their squad** — with
no one able to revive them, the game skips the DBNO state and kills them directly.

### Telemetry events for the DBNO chain

| Event | Meaning |
|---|---|
| `LogPlayerMakeGroggy` | Player enters DBNO state. Includes attacker + victim locations, weapon, `dBNOId`. |
| `LogPlayerRevive` | A teammate completes a revive. Includes reviver + victim locations, same `dBNOId`. |
| `LogPlayerKillV2` | Player dies. If `dBNOId` matches a prior `LogPlayerMakeGroggy`, victim was DBNO when killed. |

The `dBNOId` field is the join key linking all three events into one episode.

---

## Player awareness in DBNO situations

This matters for the bystander effect framing.

**What all alive teammates know automatically:**
- When a squadmate goes DBNO, every alive teammate receives an on-screen UI notification
  (a directional skull icon with the downed player's name). Noticing is therefore
  effectively 100% for alive teammates — we do not need to model it.

**What teammates do NOT automatically know:**
- Where the enemy is, or whether the enemy is still nearby.
- Whether another teammate is already moving to revive.
- Whether the downed player is being actively targeted (being finished).

These unknowns are the "interpretation" and "responsibility" stages of the bystander
model. Proxies we can build from the data: attacker distance at knock time, whether any
teammate took damage near the knock moment, number of other teammates already downed.

---

## The Recall system — do NOT confuse with DBNO revive

Some PUBG maps have a **Recall mechanic**: a *fully dead* (eliminated) teammate can be
brought back by surviving squadmates at a special terminal on the map. This is a
completely different mechanic:

| | DBNO revive | Recall |
|---|---|---|
| Victim state | Downed, crawling (health = 0) | Fully eliminated |
| Action | Any teammate nearby holds interact | Must reach a map terminal |
| Timer | ~90 s bleed-out | No urgency timer |
| Event | `LogPlayerRevive` | Different event type (not parsed) |
| Relevant to this study? | **Yes** | **No** |

`LogPlayerRevive` in our data exclusively covers DBNO revives. Recall events are
separate and not currently parsed.

---

## Coordinate system

All locations are in **Unreal Engine centimetres**. Divide by 100 to get metres.
The map is roughly 8,000 m × 8,000 m. A distance of 100 m in-game = 10,000 in raw
coordinates.
