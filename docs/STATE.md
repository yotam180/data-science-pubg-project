- [x] Research PUBG API
      Confirmed working endpoints: samples, match, telemetry CDN.
      Documented auth, rate limits (10 req/min), shard, telemetry schema.
      See docs/reference/pubg-api.md.

- [x] Build data collection pipeline
      Script fetches samples → match metadata → telemetry CDN per match.
      Filters for matchType == "official" and gameMode == "squad".
      See docs/pipeline/collection-howto.md and docs/pipeline/collection-script.md.

- [x] Collect initial dataset
      ~2,951 matches processed and stored as parquet tables.

- [x] Implement core parser
      Parses telemetry into: knocks, revives, kills, roster, positions, game_state.
      See docs/analysis/bystander-effect-research-guide.md for table schemas.

- [ ] Add LogPlayerTakeDamage to parser
      Critical for enemy density / combat pressure covariate.
      Fields needed: attacker accountId + location, victim accountId + location,
      damage, damageCauserName, damageTypeCategory, attackId, timestamp.
      Output: damage_events.parquet (or per-match like positions).

- [ ] Add LogParachuteLanding to parser
      Needed for premade squad proxy and the landing-clustering research question.
      Fields needed: character accountId + teamId + type + landing location, timestamp.
      Output: landings.parquet.

- [ ] Add LogHeal and LogPlayerAttack to parser (medium priority)
      LogHeal: secondary prosocial / preparation signal.
      LogPlayerAttack: combat activity proxy, partially redundant with TakeDamage.

- [x] Verify revive DV excludes bot revivers
      Upgraded to trichotomous outcome: 0=death, 1=human-revive, 2=bot-revive.
      Bot revivers are identified by cross-referencing reviver_id against roster
      where player_type == "user". See src/features/build_episodes.py.

- [x] Add episode-level bot filter
      Decided NOT to filter — instead bot presence is a covariate (n_alive_bot_teammates).
      Bot revivals are outcome=2; episodes with bots present test whether bots
      substitute for human prosocial behaviour. See docs/analysis/ideation-alignment.md.

- [x] Build full DBNO episode feature table
      Built in src/features/build_episodes.py → data/processed/episodes.parquet.
      Features: n_alive_human_teammates, n_alive_bot_teammates, attacker_dist_m,
      n_other_downed_teammates, teammate_knocked_recently, dist_to_zone_edge_m,
      safety_zone_radius_m, elapsed_time_s, num_alive_players, num_alive_teams,
      min_dist_human_m, n_human_within_50/100/200m, min_dist_bot_m, n_bot_within_50/100/200m,
      map_name, weapon, damage_type. DV: outcome (trichotomous), episode_duration_s.

- [ ] Build premade squad proxy features
      (a) Intra-team parachute landing spread: mean pairwise distance between
          teammates' landing positions. Low spread = likely landed together.
          Requires LogParachuteLanding parsed first.
      (b) Clan tag detection: check for shared name prefixes/suffixes within a team.
          Noisy heuristic — use as one component, not a standalone flag.

- [ ] Fetch lifetime stats for all unique players (Phase 2)
      Endpoint: GET /shards/steam/players/{accountId}/seasons/lifetime
      Cost: 1 req per unique player, ~1 player/6s = thousands/hour.
      Key fields: revives, roundsPlayed → revives_per_match as individual tendency.
      Also: kills, damageDealt, wins → skill proxy covariates.
      Do this after full collection so we have the complete player list.

- [ ] Research question: does parachute landing proximity predict revive rate?
      Hypothesis: teammates who land close together (even as strangers) develop
      implicit group identity and revive each other more later, controlling for
      physical proximity at the moment of the knock.
      Operationalize: intra-team landing spread as IV, revived as DV,
      with n_alive_teammates and min_dist_at_knock as covariates.

- [ ] Run statistical analysis
      Logistic regression: revived ~ n_alive_teammates + covariates.
      Include safety_zone_radius_m as continuous zone-phase covariate.
      Include attacker_distance_m and n_enemies_nearby (from TakeDamage) for combat pressure.
      Consider mixed-effects model with match_id as random effect.
