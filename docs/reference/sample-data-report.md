
# PUBG Sample Data Report

Sample match: `a2582e7d-1eed-479f-bc66-8d0ba6493580`
Map: Tiger_Main  |  Mode: squad  |  Duration: 1508s  |  Real players: 100


## 1. Match metadata (from SQLite `matches` table)

One row per match. This is the source of truth for status tracking and all match-level metadata.

```
  match_id                  a2582e7d-1eed-479f-bc66-8d0ba6493580
  status                    processed
  match_type                official
  game_mode                 squad
  map_name                  Tiger_Main
  duration                  1508
  created_at                2026-06-29T04:32:10Z
  num_real_players          100
  telemetry_url             https://telemetry-cdn.pubg.com/bluehole-pubg/steam/2026/06/29/04/59/46aac8a8-7377-11f1-82d4-ba2b45f2e91c-telemetry.json
  meta_fetched_at           2026-06-30T20:56:45.166235+00:00
  telem_fetched_at          2026-06-30T20:58:50.452403+00:00
  processed_at              2026-07-09T05:54:02.692551+00:00
  error                     None
  is_custom_match           None
  season_state              None
  shard_id                  None
  title_id                  None
  meta_parsed_at            None
```

## 2. Raw telemetry events

Source: `data/raw/telemetry/a2582e7d-1eed-479f-bc66-8d0ba6493580.json.gz`


### 2a. Event type counts

| Event type | Count |
|------------|-------|
| `LogItemPickup` | 8,695 |
| `LogPlayerTakeDamage` | 7,670 |
| `LogHeal` | 6,454 |
| `LogPlayerPosition` | 6,274 |
| `LogPlayerAttack` | 5,908 |
| `LogItemEquip` | 5,511 |
| `LogItemUnequip` | 5,160 |
| `LogItemDrop` | 4,544 |
| `LogItemUse` | 1,413 |
| `LogItemAttach` | 1,094 |
| `LogItemDetach` | 1,030 |
| `LogItemPickupFromLootBox` | 547 |
| `LogWeaponFireCount` | 490 |
| `LogVaultStart` | 369 |
| `LogVehicleDamage` | 328 |
| `LogObjectInteraction` | 321 |
| `LogVehicleRide` | 298 |
| `LogVehicleLeave` | 298 |
| `LogSpecialZoneInCharacters` | 231 |
| `LogPlayerUseThrowable` | 196 |
| `LogObjectDestroy` | 191 |
| `LogGameStatePeriodic` | 150 |
| `LogParachuteLanding` | 114 |
| `LogPlayerCreate` | 111 |
| `LogPlayerKillV2` | 103 |
| `LogPlayerLogout` | 102 |
| `LogPlayerMakeGroggy` | 102 |
| `LogPlayerLogin` | 100 |
| `LogArmorDestroy` | 75 |
| `LogItemPickupFromCarepackage` | 55 |
| `LogCarePackageSpawn` | 46 |
| `LogCarePackageLand` | 46 |
| `LogPlayerRevive` | 29 |
| `LogPhaseChange` | 14 |
| `LogItemPutToVehicleTrunk` | 13 |
| `LogWheelDestroy` | 5 |
| `LogSwimStart` | 3 |
| `LogItemPickupFromVehicleTrunk` | 2 |
| `LogMatchDefinition` | 1 |
| `LogMatchStart` | 1 |
| `LogPlayerUseFlareGun` | 1 |
| `LogEmPickupLiftOff` | 1 |
| `LogVehicleDestroy` | 1 |
| `LogMatchEnd` | 1 |

### 2b. Sample event — one example per key event type

These are actual raw JSON objects exactly as they come off the CDN.

#### `LogMatchStart`

```json
{
  "_T": "LogMatchStart",
  "mapName": "Tiger_Main",
  "weatherId": "Sunset",
  "characters": [
    {
      "character": {
        "name": "Xyglzptl734",
        "teamId": 27,
        "health": 100,
        "location": {
          "x": 728144.8125,
          "y": 329897.40625,
          "z": 3025.300048828125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.503a115ac9684c5daa4c03edc2284443",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "akgkz8hqfb",
        "teamId": 22,
        "health": 100,
        "location": {
          "x": 728305.625,
          "y": 330439.875,
          "z": 3025.300048828125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.c14b510998b14ab5bab45acb04b1dc5c",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "ZQZXX",
        "teamId": 4,
        "health": 100,
        "location": {
          "x": 725125.75,
          "y": 327530.21875,
          "z": 3024.89990234375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.5f00ccdb02f74e00ae1a9cd8694eb24c",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Ylej",
        "teamId": 24,
        "health": 100,
        "location": {
          "x": 727674.5,
          "y": 330470.71875,
          "z": 3025.300048828125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.6733079262594d81af224c8d74544b29",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Rookie_2huo",
        "teamId": 25,
        "health": 100,
        "location": {
          "x": 726765.9375,
          "y": 329310.90625,
          "z": 3025.300048828125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.02104f8a325e4cde908840c4e0d09625",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Eve_luna__",
        "teamId": 3,
        "health": 100,
        "location": {
          "x": 729056.5625,
          "y": 330211.65625,
          "z": 3025.31005859375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.76904eab62b241cca3f07e50b85d1f2b",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "pw4mlt3h9ib",
        "teamId": 4,
        "health": 100,
        "location": {
          "x": 726926.3125,
          "y": 331641.34375,
          "z": 3025.280029296875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.b577e0e6136740c4995dce9f6798aa7e",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "jvyji47927",
        "teamId": 1,
        "health": 100,
        "location": {
          "x": 731386.1875,
          "y": 329791.96875,
          "z": 3047.58203125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.817cb86943eb4b25a86b8324f41854ca",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "9u9o_",
        "teamId": 23,
        "health": 100,
        "location": {
          "x": 727401.625,
          "y": 330209.59375,
          "z": 3025.300048828125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.36bd0eefc803487aa8ec8b9b1600fd90",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "y211isolego",
        "teamId": 1,
        "health": 100,
        "location": {
          "x": 730126.5625,
          "y": 332328.4375,
          "z": 3457.4599609375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.aefa828904024f6ab5de8c4ab18be871",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Bgpbuobr960",
        "teamId": 7,
        "health": 100,
        "location": {
          "x": 570279.3125,
          "y": 99615,
          "z": 996.2999877929688
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.b9ee931a662642cda6a7ce9cc61c02a6",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "yhd3dctj",
        "teamId": 7,
        "health": 100,
        "location": {
          "x": 565074.8125,
          "y": 91967.15625,
          "z": 720.2999877929688
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.b02885a2716b42d48f1561a89a2360f5",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "CVVBCVBCB",
        "teamId": 26,
        "health": 100,
        "location": {
          "x": 572180.3125,
          "y": 98911.5,
          "z": 840.0399780273438
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.994a33af263a42eba183e061cedfb1a2",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Ma1b0w3N1t1AoD0n",
        "teamId": 8,
        "health": 100,
        "location": {
          "x": 570992.9375,
          "y": 100395.6796875,
          "z": 840.0399780273438
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.31f31e6c88ec4f4bba7808287d81bdcd",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Zmlllll66",
        "teamId": 6,
        "health": 100,
        "location": {
          "x": 565107.875,
          "y": 96152.828125,
          "z": -397.9200134277344
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.d4de69273dca49cfada2e477ad5f2140",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "W-9499",
        "teamId": 3,
        "health": 100,
        "location": {
          "x": 727357.625,
          "y": 332387.71875,
          "z": 3488.1201171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.702cd028d9ef422a91173f620fb8a150",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "p1faajzb",
        "teamId": 2,
        "health": 100,
        "location": {
          "x": 570784.625,
          "y": 99332.703125,
          "z": 996.2999877929688
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.03911122d1f543c9bceed263e556ed7b",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "wdnlm88999",
        "teamId": 21,
        "health": 100,
        "location": {
          "x": 571653.8125,
          "y": 101034.09375,
          "z": 1872.9000244140625
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.a6f52bee941a459f9817a4de75c3c547",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "g7dgdz",
        "teamId": 10,
        "health": 100,
        "location": {
          "x": 572288.4375,
          "y": 100262.9375,
          "z": 1873.050048828125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.98727a04b7c840708fa2b4e8d61bde08",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "dyhn1785",
        "teamId": 3,
        "health": 100,
        "location": {
          "x": 727702.375,
          "y": 328821.25,
          "z": 2997.31005859375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.768ca89f9b5544bdb48b0047f0cf85f6",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "SEJFB666",
        "teamId": 4,
        "health": 100,
        "location": {
          "x": 727343.25,
          "y": 329837.71875,
          "z": 3025.300048828125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.e93ceda035c745b19d20095a57c38ba6",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "17Shou497648616",
        "teamId": 22,
        "health": 100,
        "location": {
          "x": 727968.9375,
          "y": 329745.90625,
          "z": 3025.070068359375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.714c8d5f5e22408bafeab70b74b82266",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "XiHUAN_Saob1",
        "teamId": 18,
        "health": 100,
        "location": {
          "x": 572218,
          "y": 100331.3828125,
          "z": 1873.1400146484375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.164530473b5340b0a62f6a3756153a1e",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "yiyiqiaoqiao",
        "teamId": 6,
        "health": 100,
        "location": {
          "x": 570051.75,
          "y": 99544.890625,
          "z": 996.2899780273438
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.61695509be2f4c8696e65492e58c0ee6",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "m5sJ",
        "teamId": 21,
        "health": 100,
        "location": {
          "x": 572335.3125,
          "y": 100387.1875,
          "z": 1820.18994140625
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.162b510a28e84878b8e4dabc6ea6f129",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "WU-10CM",
        "teamId": 5,
        "health": 100,
        "location": {
          "x": 476543.71875,
          "y": 366456.46875,
          "z": 3472.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.5aaf15116abc45fbb58b66e12be5ddf9",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "zjwxq010203",
        "teamId": 6,
        "health": 100,
        "location": {
          "x": 571075.625,
          "y": 100014.796875,
          "z": 996.2999877929688
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.00af1f7185cc48e5858b60dcb02a5f84",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "toxio24677",
        "teamId": 7,
        "health": 100,
        "location": {
          "x": 574314.1875,
          "y": 97787.3671875,
          "z": -263.30670166015625
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.6e34c6046d7b4defbc74ed63d17f7701",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "ddfdfffddd",
        "teamId": 18,
        "health": 100,
        "location": {
          "x": 571167.9375,
          "y": 95654.796875,
          "z": -180.0500030517578
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.86d9e29e2f4848648e7f899a203a9606",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Qjvfzwej606",
        "teamId": 2,
        "health": 100,
        "location": {
          "x": 570968.125,
          "y": 97912.703125,
          "z": 996.2999877929688
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.ee5f3d723e7446ce99192487439dede5",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "gnd8rxms6e",
        "teamId": 12,
        "health": 100,
        "location": {
          "x": 476331.71875,
          "y": 365210.90625,
          "z": 3473.5
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.1458bdd9276b4956a0362ed6ecd2958a",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "TaReM-1",
        "teamId": 9,
        "health": 100,
        "location": {
          "x": 475222.1875,
          "y": 366476.09375,
          "z": 3472.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.12bdf43b43f442c6ad1c74ae2af953c8",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "buzhidao-__-",
        "teamId": 10,
        "health": 100,
        "location": {
          "x": 571372,
          "y": 97967,
          "z": 996.2999877929688
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.adf309b125834f778a92c19f5d492aa9",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Pissgr730",
        "teamId": 21,
        "health": 100,
        "location": {
          "x": 571503.8125,
          "y": 98179,
          "z": 996.2999877929688
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.04310811341941aeabbd7d631d166a7c",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "July_7o",
        "teamId": 12,
        "health": 100,
        "location": {
          "x": 475158.71875,
          "y": 366821.1875,
          "z": 3472.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.33793bf2b4be4948a89a2d87b3c929d6",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "TTT----H",
        "teamId": 10,
        "health": 100,
        "location": {
          "x": 573093.125,
          "y": 99318.21875,
          "z": 1873.010009765625
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.b484df97b866455f9fb1a6b99c90d119",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "QING-0310",
        "teamId": 12,
        "health": 100,
        "location": {
          "x": 476187.40625,
          "y": 364411,
          "z": 3472.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.dbc0f4eb545544cd8036ce7ac977d8e3",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "GuaishuhsuYYDS",
        "teamId": 16,
        "health": 100,
        "location": {
          "x": 473976.1875,
          "y": 365945.8125,
          "z": 3473.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.dfea4aa64a0142b599a24fd848c27b18",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "gyug17y3yv",
        "teamId": 25,
        "health": 100,
        "location": {
          "x": 728423.5,
          "y": 329929.8125,
          "z": 3025.300048828125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.7a7d2f25e04c45568f983bcc8df7eda9",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "m1hHa5DeLkGFE",
        "teamId": 2,
        "health": 100,
        "location": {
          "x": 571116.5,
          "y": 99739.703125,
          "z": 996.2999877929688
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.a29d4e0fe2cb47da96be7d4ae58f684f",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "aihukeyu",
        "teamId": 16,
        "health": 100,
        "location": {
          "x": 476036,
          "y": 366128,
          "z": 3473.89990234375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.c926222bc9b24338ad9c84c4cf11b05a",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "lo0oo0oo0oo0oo0o",
        "teamId": 12,
        "health": 100,
        "location": {
          "x": 476590.3125,
          "y": 365473.71875,
          "z": 3473.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.7af851704b1045cbb2b818d6c81fee9e",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "MP_MERCEDES",
        "teamId": 22,
        "health": 100,
        "location": {
          "x": 734146.3125,
          "y": 320031.46875,
          "z": 3077.090087890625
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.04c90836716f4bdca24a0bb17faaf229",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "lzud7546",
        "teamId": 2,
        "health": 100,
        "location": {
          "x": 571339.5,
          "y": 98911,
          "z": 996.2999877929688
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.d0881d37fff14ca4981d4dbe4edd1dbd",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "jasgdajpew4377",
        "teamId": 16,
        "health": 100,
        "location": {
          "x": 474350.59375,
          "y": 364829.40625,
          "z": 3472.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.15a6a1360cc24ac1a3e7c6224069a56e",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Pdtjpgqc186",
        "teamId": 18,
        "health": 100,
        "location": {
          "x": 571930.625,
          "y": 98223.296875,
          "z": 996.2999877929688
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.8f793acd30b249ebbc10c36b43df8fd9",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "F-G9-5",
        "teamId": 8,
        "health": 100,
        "location": {
          "x": 571498.6875,
          "y": 99939.59375,
          "z": 840.0399780273438
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.998951637b7b4516ade4e8bf4422ea49",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "wtmsqg",
        "teamId": 3,
        "health": 100,
        "location": {
          "x": 727050.75,
          "y": 331260.15625,
          "z": 3025.169921875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.855d584a6e7c41f6bc471617300b46c3",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "wuweihao7667",
        "teamId": 13,
        "health": 100,
        "location": {
          "x": 475606.40625,
          "y": 365984.71875,
          "z": 3473.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.3b56975b0ea2462dbc403a5e63df9459",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "oCr952RPJeSwH",
        "teamId": 16,
        "health": 100,
        "location": {
          "x": 477009.09375,
          "y": 363115.4375,
          "z": 4338.580078125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.1dced6f4c9f54e0eaf60655ced355ab9",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "atsxd91351",
        "teamId": 9,
        "health": 100,
        "location": {
          "x": 475350.40625,
          "y": 364198.59375,
          "z": 3472.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.0910611d56fe44369e5a3feadd44de8a",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "FK---MOM",
        "teamId": 11,
        "health": 100,
        "location": {
          "x": 474915.71875,
          "y": 366828.1875,
          "z": 3472.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.576d8692fe544ea4a57b2192f6781e86",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Trac8190",
        "teamId": 8,
        "health": 100,
        "location": {
          "x": 570293.9375,
          "y": 98416.90625,
          "z": 720.2999877929688
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.54d8279fd65d4a2bb5930db4df0c865b",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "iyshhej2r4rq",
        "teamId": 17,
        "health": 100,
        "location": {
          "x": 476016.59375,
          "y": 365729.59375,
          "z": 3473.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.1c88b69995e649809f292ef3b86ce148",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "M4A1-laojiu",
        "teamId": 13,
        "health": 100,
        "location": {
          "x": 472579.53125,
          "y": 365320.1875,
          "z": 3473.159912109375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.ee6360e53ce941f7aa0a8b5e308be959",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "XCS-JIUSHIWO",
        "teamId": 13,
        "health": 100,
        "location": {
          "x": 476469.71875,
          "y": 365650.90625,
          "z": 3473.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.c189f8412c8d461e9f60040d4e82e682",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "KIAMARGOHOI",
        "teamId": 6,
        "health": 100,
        "location": {
          "x": 571048.1875,
          "y": 98133.203125,
          "z": 996.2999877929688
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.b8908ee89e684e74a3925af533d2ae96",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Sirius-Wangsir",
        "teamId": 20,
        "health": 100,
        "location": {
          "x": 475587.09375,
          "y": 365551.28125,
          "z": 3473.159912109375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.1448951cf6114b5b9506062b53fdfef3",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Coke_PongZi",
        "teamId": 11,
        "health": 100,
        "location": {
          "x": 474805,
          "y": 365543.71875,
          "z": 3473.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.1c6551d01fa04b33a48689844f184a03",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "xytpdtlwb",
        "teamId": 11,
        "health": 100,
        "location": {
          "x": 476588.3125,
          "y": 366388,
          "z": 3472.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.73ce6fb182f34779b1ccb7b5723c4d76",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "g152duf1",
        "teamId": 28,
        "health": 100,
        "location": {
          "x": 726554.1875,
          "y": 330441.40625,
          "z": 3025.300048828125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.ff0c907c43bf4afab59883d7f06ae1dc",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "dcdcdc1345",
        "teamId": 27,
        "health": 100,
        "location": {
          "x": 727212.5,
          "y": 328966.625,
          "z": 2977.139892578125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.049461f345c646babd1f1312faeb2080",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "qcnnp75071",
        "teamId": 1,
        "health": 100,
        "location": {
          "x": 730097.5,
          "y": 331483.3125,
          "z": 3982.489990234375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.fe8a32370b794ea38d9aff5ecfe73b87",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "CCRRZZRR",
        "teamId": 9,
        "health": 100,
        "location": {
          "x": 474161.90625,
          "y": 365556,
          "z": 3473.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.3603d34cf9cd45ffb9fef0523da6210c",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "lw_4AM_475050",
        "teamId": 13,
        "health": 100,
        "location": {
          "x": 476278.90625,
          "y": 365664.28125,
          "z": 3473.159912109375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.890ae133f0824b54a763e37a15782e24",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "PPTV------10001",
        "teamId": 17,
        "health": 100,
        "location": {
          "x": 475916.40625,
          "y": 366304,
          "z": 3472.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.f1142afa1d6b42fc92d25050dc1e0990",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "ca1zhensx",
        "teamId": 29,
        "health": 100,
        "location": {
          "x": 727107.625,
          "y": 331336.84375,
          "z": 3025.31005859375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.6508f32e791f4aa8924c1400d03cbc9a",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "wbasj",
        "teamId": 27,
        "health": 100,
        "location": {
          "x": 726459.6875,
          "y": 329370.5,
          "z": 3025.10009765625
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.f82f4747f2aa4dc2a7162541a363036c",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "win2berlin_",
        "teamId": 15,
        "health": 100,
        "location": {
          "x": 728254.75,
          "y": 332676.90625,
          "z": 3150.62060546875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.a9296311fa2d4ee7970188d91f67518e",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "WUdi_beiliya",
        "teamId": 15,
        "health": 100,
        "location": {
          "x": 728228.8125,
          "y": 332394.0625,
          "z": 3058.030029296875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.def387af37d741639226fec88219cb15",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "kissuwww",
        "teamId": 25,
        "health": 100,
        "location": {
          "x": 727282.8125,
          "y": 329785.21875,
          "z": 3025.31005859375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.eeb7bde7c98e4acaafaa16d99667f818",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "AKA-888D",
        "teamId": 5,
        "health": 100,
        "location": {
          "x": 476434.46875,
          "y": 365895.53125,
          "z": 3473.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.3912986db75e4f9da2990bd47c21b28d",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "xzcl0818",
        "teamId": 9,
        "health": 100,
        "location": {
          "x": 475718.46875,
          "y": 364808.46875,
          "z": 3472.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.b86ecb94585e43fd947fbcc16069919e",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "jsgo1829",
        "teamId": 20,
        "health": 100,
        "location": {
          "x": 474620.71875,
          "y": 366631.71875,
          "z": 3472.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.3a61f02867ae491fa3c75d94e044bade",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Anii99",
        "teamId": 10,
        "health": 100,
        "location": {
          "x": 572290.6875,
          "y": 98331.296875,
          "z": 996.2999877929688
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.201d3b92e71d4776b0a411a0d5c99db5",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "A-Water0159",
        "teamId": 29,
        "health": 100,
        "location": {
          "x": 727186.9375,
          "y": 331325.9375,
          "z": 3025.27001953125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.eabe8f6788d141a5b6c08970bdde16d6",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "NIKE3066",
        "teamId": 11,
        "health": 100,
        "location": {
          "x": 475976.3125,
          "y": 364727.53125,
          "z": 3472.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.9e7a6c61b9154bea9a255c132e1b702a",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "ygtgc_OH",
        "teamId": 1,
        "health": 100,
        "location": {
          "x": 727991.75,
          "y": 330030.71875,
          "z": 3025.139892578125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.2e3bbcf7efe94a168f031292388ddecd",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "djjvd03138",
        "teamId": 25,
        "health": 100,
        "location": {
          "x": 727145.125,
          "y": 330063.21875,
          "z": 3025.300048828125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.0e01774e24c04ca1bbc035128707e1fc",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "innuo8k38x",
        "teamId": 20,
        "health": 100,
        "location": {
          "x": 474965.1875,
          "y": 366522.71875,
          "z": 3472.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.2e24a02559154ef6904dd76285a9b6ff",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "xipkh32990",
        "teamId": 19,
        "health": 100,
        "location": {
          "x": 732558.75,
          "y": 323222.625,
          "z": 3084.989990234375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.b3c9883ede0d42c296d2f46ca283153d",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "GuLy-A",
        "teamId": 21,
        "health": 100,
        "location": {
          "x": 571740.1875,
          "y": 100963.046875,
          "z": 1865.43994140625
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.d5484650f4504bb391a11bb2490088db",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "174cm-56kg-17-05",
        "teamId": 8,
        "health": 100,
        "location": {
          "x": 571155.5,
          "y": 99913.203125,
          "z": 996.2999877929688
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.b5aa050172ca4e3aa56f3d5c9226a003",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Zhactt559",
        "teamId": 31,
        "health": 100,
        "location": {
          "x": 728268.1875,
          "y": 329338.59375,
          "z": 3025.300048828125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.3c1684cfcd344a23a1b488ac5f43be54",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "dabaidan000",
        "teamId": 20,
        "health": 100,
        "location": {
          "x": 474681.40625,
          "y": 365524.40625,
          "z": 3473.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.b39259f364544ef8b024f907ef187e95",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Ngyyyyyyy1",
        "teamId": 17,
        "health": 100,
        "location": {
          "x": 475214.3125,
          "y": 366211.90625,
          "z": 3472.14990234375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.b52eee4f21b747b8b42ca7988ac069a6",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "1Ba1Fen_",
        "teamId": 29,
        "health": 100,
        "location": {
          "x": 728307.0625,
          "y": 330199.09375,
          "z": 3025.31005859375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.8c7c1551a57044789774bd4c881139c6",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Fxy1110_",
        "teamId": 15,
        "health": 100,
        "location": {
          "x": 728420.9375,
          "y": 332985.15625,
          "z": 3058.030029296875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.5d7edf162e5746798228e2a335d2232c",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "LSNDC_18cm",
        "teamId": 31,
        "health": 100,
        "location": {
          "x": 726774.8125,
          "y": 329133.90625,
          "z": 3024.699951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.d2895a6eb42749acaa572ccb657ee4f9",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "xhxh07",
        "teamId": 15,
        "health": 100,
        "location": {
          "x": 728258.75,
          "y": 332465.78125,
          "z": 3058.030029296875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.7c4aaa130b904c5a99dabef3db7e38e1",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "rbxrVgLT",
        "teamId": 18,
        "health": 100,
        "location": {
          "x": 570222.3125,
          "y": 98452.84375,
          "z": 720.2999877929688
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.9e679592a50646e8a4fb11ac6ad27385",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "alowkeyguy",
        "teamId": 14,
        "health": 100,
        "location": {
          "x": 727590.75,
          "y": 328790.40625,
          "z": 3025.300048828125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.eafcf05f51d944a2a749186f7cc095dd",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "naizitaixiao000",
        "teamId": 31,
        "health": 100,
        "location": {
          "x": 727456.5,
          "y": 330268,
          "z": 3025.300048828125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.d58c62f7e0924ffcb74e7c5815503fcb",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "TuTaciii-1010",
        "teamId": 17,
        "health": 100,
        "location": {
          "x": 474260.90625,
          "y": 364737.90625,
          "z": 3472.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.795f73d35570478fa02f8483ca2cd82f",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Lovey7c_-",
        "teamId": 5,
        "health": 100,
        "location": {
          "x": 476113.90625,
          "y": 366147,
          "z": 3473.89990234375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.8c99f7fa326240c8810488e1b0f63d95",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "KFC923720",
        "teamId": 31,
        "health": 100,
        "location": {
          "x": 727184.375,
          "y": 331176.9375,
          "z": 3025.31005859375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.5486d1783b99450883c38fce497ddb81",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "MXH--youyuanren",
        "teamId": 30,
        "health": 100,
        "location": {
          "x": 728202.1875,
          "y": 329841.5,
          "z": 3025.300048828125
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.1b9c25bdf6244d7f8c0d435cbd5689d9",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "4Am-Jasonm",
        "teamId": 22,
        "health": 100,
        "location": {
          "x": 728073.4375,
          "y": 329384.40625,
          "z": 3025.31005859375
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.93dd9349c8d74705a0d37db23cf14b1a",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "Easry77",
        "teamId": 7,
        "health": 100,
        "location": {
          "x": 572591,
          "y": 100070.6015625,
          "z": 1820.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.351a60af89364be8ae8f4f1cd65dc8a0",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    },
    {
      "character": {
        "name": "nEdy7nZOwSf",
        "teamId": 5,
        "health": 100,
        "location": {
          "x": 476062,
          "y": 366387.3125,
          "z": 3472.199951171875
        },
        "ranking": 0,
        "individualRanking": 0,
        "accountId": "account.755e8a7942b54f22827db0d01887763e",
        "isInBlueZone": false,
        "isInRedZone": false,
        "inSpecialZone": "None",
        "isInVehicle": false,
        "zone": [],
        "type": "user",
        "isDBNO": false
      },
      "primaryWeaponFirst": "",
      "primaryWeaponSecond": "",
      "secondaryWeapon": "",
      "spawnKitIndex": 0
    }
  ],
  "cameraViewBehaviour": "FpsAndTps",
  "teamSize": 4,
  "isCustomGame": false,
  "isEventMode": false,
  "blueZoneCustomOptions": "[]",
  "common": {
    "isGame": 0.10000000149011612
  },
  "_D": "2026-06-29T04:32:10.850Z"
}
```

#### `LogPlayerPosition`

```json
{
  "_T": "LogPlayerPosition",
  "character": {
    "name": "wdnlm88999",
    "teamId": 21,
    "health": 100,
    "location": {
      "x": 572193.75,
      "y": 99143.9765625,
      "z": 998.1434326171875
    },
    "ranking": 0,
    "individualRanking": 0,
    "accountId": "account.a6f52bee941a459f9817a4de75c3c547",
    "isInBlueZone": false,
    "isInRedZone": false,
    "inSpecialZone": "None",
    "isInVehicle": false,
    "zone": [],
    "type": "user",
    "isDBNO": false
  },
  "vehicle": null,
  "elapsedTime": 0,
  "numAlivePlayers": 95,
  "common": {
    "isGame": 0
  },
  "_D": "2026-06-29T04:31:10.437Z"
}
```

#### `LogPlayerMakeGroggy`

```json
{
  "_T": "LogPlayerMakeGroggy",
  "attackId": 117440623,
  "attacker": {
    "name": "pw4mlt3h9ib",
    "teamId": 4,
    "health": 100,
    "location": {
      "x": 575397.625,
      "y": 544646.5625,
      "z": 1484.77001953125
    },
    "ranking": 0,
    "individualRanking": 0,
    "accountId": "account.b577e0e6136740c4995dce9f6798aa7e",
    "isInBlueZone": false,
    "isInRedZone": false,
    "inSpecialZone": "None",
    "isInVehicle": false,
    "zone": [],
    "type": "user",
    "isDBNO": false
  },
  "victim": {
    "name": "yhd3dctj",
    "teamId": 7,
    "health": 0,
    "location": {
      "x": 575166.5,
      "y": 543243.9375,
      "z": 1384.8499755859375
    },
    "ranking": 0,
    "individualRanking": 0,
    "accountId": "account.b02885a2716b42d48f1561a89a2360f5",
    "isInBlueZone": false,
    "isInRedZone": false,
    "inSpecialZone": "None",
    "isInVehicle": false,
    "zone": [],
    "type": "user",
    "isDBNO": true
  },
  "damageReason": "LegShot",
  "damageTypeCategory": "Damage_Gun",
  "damageCauserName": "WeapMP5K_C",
  "damageCauserAdditionalInfo": [],
  "victimWeapon": "",
  "victimWeaponAdditionalInfo": [],
  "distance": 1425.0472412109375,
  "isAttackerInVehicle": false,
  "dBNOId": 201326592,
  "isThroughPenetrableWall": false,
  "common": {
    "isGame": 0.10000000149011612
  },
  "_D": "2026-06-29T04:33:18.843Z"
}
```

#### `LogPlayerRevive`

```json
{
  "_T": "LogPlayerRevive",
  "reviver": {
    "name": "dyhn1785",
    "teamId": 3,
    "health": 100,
    "location": {
      "x": 501708,
      "y": 511250.09375,
      "z": 6231.68017578125
    },
    "ranking": 0,
    "individualRanking": 0,
    "accountId": "account.768ca89f9b5544bdb48b0047f0cf85f6",
    "isInBlueZone": false,
    "isInRedZone": false,
    "inSpecialZone": "None",
    "isInVehicle": false,
    "zone": [
      "buksansa"
    ],
    "type": "user",
    "isDBNO": false
  },
  "victim": {
    "name": "wtmsqg",
    "teamId": 3,
    "health": 10,
    "location": {
      "x": 501779,
      "y": 511213.03125,
      "z": 6231.68017578125
    },
    "ranking": 0,
    "individualRanking": 0,
    "accountId": "account.855d584a6e7c41f6bc471617300b46c3",
    "isInBlueZone": false,
    "isInRedZone": false,
    "inSpecialZone": "None",
    "isInVehicle": false,
    "zone": [
      "buksansa"
    ],
    "type": "user",
    "isDBNO": false
  },
  "dBNOId": 805306368,
  "useTraumaBag": false,
  "common": {
    "isGame": 1
  },
  "_D": "2026-06-29T04:34:18.546Z"
}
```

#### `LogPlayerKillV2`

```json
{
  "_T": "LogPlayerKillV2",
  "attackId": 50331728,
  "dBNOId": 201326592,
  "victimGameResult": {
    "rank": 0,
    "gameResult": "",
    "teamId": 7,
    "stats": {
      "killCount": 0,
      "distanceOnFoot": 63.18967819213867,
      "distanceOnSwim": 0,
      "distanceOnVehicle": 0,
      "distanceOnParachute": 321.7090148925781,
      "distanceOnFreefall": 1546.606201171875,
      "bpRewardDetail": {
        "byPlayTime": 0,
        "byRanking": 0,
        "byKills": 0,
        "byDamageDealt": 0,
        "boostAmount": 0,
        "byModeScore": 0
      },
      "arcadeRewardDetail": {
        "byPlayTime": 0
      },
      "statTrakDataPairs": [
        {
          "gameItemId": "Item_Skin_Saiga12_2605_01_C",
          "value": 6
        },
        {
          "gameItemId": "Item_Skin_SKS_Apocalypse_01_C",
          "value": 0
        },
        {
          "gameItemId": "Item_Skin_M1897_2505_01_C",
          "value": 1
        },
        {
          "gameItemId": "Item_Skin_Kar98k_Apocalypse_01_C",
          "value": 8
        }
      ],
      "headshotStatTrakDataPairs": []
    },
    "accountId": "account.b02885a2716b42d48f1561a89a2360f5",
    "isRewardAbuse": false
  },
  "victim": {
    "name": "yhd3dctj",
    "teamId": 7,
    "health": 0,
    "location": {
      "x": 575500.5,
      "y": 542076,
      "z": 1185.5799560546875
    },
    "ranking": 0,
    "individualRanking": 99,
    "accountId": "account.b02885a2716b42d48f1561a89a2360f5",
    "isInBlueZone": false,
    "isInRedZone": false,
    "inSpecialZone": "None",
    "isInVehicle": false,
    "zone": [],
    "type": "user",
    "isDBNO": true
  },
  "victimVehicle": {
    "vehicleType": "",
    "vehicleId": "",
    "seatIndex": -1,
    "healthPercent": 0,
    "feulPercent": 0,
    "altitudeAbs": 0,
    "altitudeRel": 0,
    "velocity": 0,
    "isWheelsInAir": false,
    "isInWaterVolume": false,
    "isEngineOn": true,
    "location": {
      "x": 0,
      "y": 0,
      "z": 0
    }
  },
  "victimWeapon": "",
  "victimWeaponAdditionalInfo": [],
  "dBNOMaker": {
    "name": "pw4mlt3h9ib",
    "teamId": 4,
    "health": 100,
    "location": {
      "x": 575760.6875,
      "y": 546634.5625,
      "z": 1497.8900146484375
    },
    "ranking": 0,
    "individualRanking": 0,
    "accountId": "account.b577e0e6136740c4995dce9f6798aa7e",
    "isInBlueZone": false,
    "isInRedZone": false,
    "inSpecialZone": "None",
    "isInVehicle": false,
    "zone": [],
    "type": "user",
    "isDBNO": false
  },
  "dBNODamageInfo": {
    "damageReason": "LegShot",
    "damageTypeCategory": "Damage_Gun",
    "damageCauserName": "WeapMP5K_C",
    "additionalInfo": [],
    "distance": 1425.0472412109375,
    "isThroughPenetrableWall": false
  },
  "finisher": {
    "name": "ZQZXX",
    "teamId": 4,
    "health": 100,
    "location": {
      "x": 575921.5,
      "y": 543438.1875,
      "z": 1438.8399658203125
    },
    "ranking": 0,
    "individualRanking": 0,
    "accountId": "account.5f00ccdb02f74e00ae1a9cd8694eb24c",
    "isInBlueZone": false,
    "isInRedZone": false,
    "inSpecialZone": "None",
    "isInVehicle": false,
    "zone": [],
    "type": "user",
    "isDBNO": false
  },
  "finishDamageInfo": {
    "damageReason": "TorsoShot",
    "damageTypeCategory": "Damage_Gun",
    "damageCauserName": "WeapBerreta686_C",
    "additionalInfo": [],
    "distance": 1448.0802001953125,
    "isThroughPenetrableWall": false
  },
  "killer": {
    "name": "pw4mlt3h9ib",
    "teamId": 4,
    "health": 100,
    "location": {
      "x": 575760.6875,
      "y": 546634.5625,
      "z": 1497.8900146484375
    },
    "ranking": 0,
    "individualRanking": 0,
    "accountId": "account.b577e0e6136740c4995dce9f6798aa7e",
    "isInBlueZone": false,
    "isInRedZone": false,
    "inSpecialZone": "None",
    "isInVehicle": false,
    "zone": [],
    "type": "user",
    "isDBNO": false
  },
  "killerDamageInfo": {
    "damageReason": "LegShot",
    "damageTypeCategory": "Damage_Gun",
    "damageCauserName": "WeapMP5K_C",
    "additionalInfo": [],
    "distance": 1425.0472412109375,
    "isThroughPenetrableWall": false
  },
  "killerVehicle": {
    "vehicleType": "",
    "vehicleId": "",
    "seatIndex": -1,
    "healthPercent": 0,
    "feulPercent": 0,
    "altitudeAbs": 0,
    "altitudeRel": 0,
    "velocity": 0,
    "isWheelsInAir": false,
    "isInWaterVolume": false,
    "isEngineOn": true,
    "location": {
      "x": 0,
      "y": 0,
      "z": 0
    }
  },
  "assists_AccountId": [
    "account.5f00ccdb02f74e00ae1a9cd8694eb24c"
  ],
  "teamKillers_AccountId": [],
  "isSuicide": false,
  "common": {
    "isGame": 0.10000000149011612
  },
  "_D": "2026-06-29T04:33:33.738Z"
}
```

#### `LogGameStatePeriodic`

```json
{
  "_T": "LogGameStatePeriodic",
  "gameState": {
    "elapsedTime": 9,
    "numStartTeams": 31,
    "numAliveTeams": 31,
    "numParticipatedTeams": 31,
    "numJoinPlayers": 100,
    "numStartPlayers": 100,
    "numAlivePlayers": 100,
    "numParticipatedPlayers": 100,
    "safetyZonePosition": {
      "x": 408000,
      "y": 408000,
      "z": 0
    },
    "safetyZoneRadius": 581999.125,
    "poisonGasWarningPosition": {
      "x": 0,
      "y": 0,
      "z": 0
    },
    "poisonGasWarningRadius": 0,
    "redZonePosition": {
      "x": 0,
      "y": 0,
      "z": 0
    },
    "redZoneRadius": 0,
    "blackZonePosition": {
      "x": 0,
      "y": 0,
      "z": 0
    },
    "blackZoneRadius": 0
  },
  "common": {
    "isGame": 0.10000000149011612
  },
  "_D": "2026-06-29T04:32:21.301Z"
}
```

#### `LogItemPickup`

```json
{
  "_T": "LogItemPickup",
  "character": {
    "name": "Xyglzptl734",
    "teamId": 27,
    "health": 100,
    "location": {
      "x": 907211.875,
      "y": 697336.25,
      "z": 150208
    },
    "ranking": 0,
    "individualRanking": 0,
    "accountId": "account.503a115ac9684c5daa4c03edc2284443",
    "isInBlueZone": false,
    "isInRedZone": false,
    "inSpecialZone": "None",
    "isInVehicle": true,
    "zone": [],
    "type": "user",
    "isDBNO": false
  },
  "item": {
    "itemId": "Item_Back_B_01_StartParachutePack_C",
    "stackCount": 1,
    "category": "Equipment",
    "subCategory": "backpack",
    "attachedItems": []
  },
  "common": {
    "isGame": 0.10000000149011612
  },
  "_D": "2026-06-29T04:32:10.893Z"
}
```

#### `LogHeal`

```json
{
  "_T": "LogHeal",
  "character": {
    "name": "Ma1b0w3N1t1AoD0n",
    "teamId": 8,
    "health": 43.00568389892578,
    "location": {
      "x": 504131.375,
      "y": 512948.84375,
      "z": 6538.27978515625
    },
    "ranking": 0,
    "individualRanking": 0,
    "accountId": "account.31f31e6c88ec4f4bba7808287d81bdcd",
    "isInBlueZone": false,
    "isInRedZone": false,
    "inSpecialZone": "None",
    "isInVehicle": false,
    "zone": [
      "buksansa"
    ],
    "type": "user",
    "isDBNO": false
  },
  "item": {
    "itemId": "Item_Heal_FirstAid_C",
    "stackCount": 1,
    "category": "Use",
    "subCategory": "Heal",
    "attachedItems": []
  },
  "healAmount": 15,
  "common": {
    "isGame": 1
  },
  "_D": "2026-06-29T04:33:47.362Z"
}
```

#### `LogParachuteLanding`

```json
{
  "_T": "LogParachuteLanding",
  "character": {
    "name": "ZQZXX",
    "teamId": 4,
    "health": 100,
    "location": {
      "x": 577131.9375,
      "y": 543395.3125,
      "z": 1416.1611328125
    },
    "ranking": 0,
    "individualRanking": 0,
    "accountId": "account.5f00ccdb02f74e00ae1a9cd8694eb24c",
    "isInBlueZone": false,
    "isInRedZone": false,
    "inSpecialZone": "None",
    "isInVehicle": false,
    "zone": [],
    "type": "user",
    "isDBNO": false
  },
  "distance": 325.0790710449219,
  "common": {
    "isGame": 0.10000000149011612
  },
  "_D": "2026-06-29T04:33:09.459Z"
}
```

#### `LogPhaseChange`

```json
{
  "_T": "LogPhaseChange",
  "phase": 1,
  "playersInWhiteCircle": [
    "account.817cb86943eb4b25a86b8324f41854ca",
    "account.36bd0eefc803487aa8ec8b9b1600fd90",
    "account.aefa828904024f6ab5de8c4ab18be871",
    "account.03911122d1f543c9bceed263e556ed7b",
    "account.164530473b5340b0a62f6a3756153a1e",
    "account.86d9e29e2f4848648e7f899a203a9606",
    "account.ee5f3d723e7446ce99192487439dede5",
    "account.dfea4aa64a0142b599a24fd848c27b18",
    "account.a29d4e0fe2cb47da96be7d4ae58f684f",
    "account.c926222bc9b24338ad9c84c4cf11b05a",
    "account.d0881d37fff14ca4981d4dbe4edd1dbd",
    "account.15a6a1360cc24ac1a3e7c6224069a56e",
    "account.8f793acd30b249ebbc10c36b43df8fd9",
    "account.3b56975b0ea2462dbc403a5e63df9459",
    "account.1dced6f4c9f54e0eaf60655ced355ab9",
    "account.1c88b69995e649809f292ef3b86ce148",
    "account.ee6360e53ce941f7aa0a8b5e308be959",
    "account.c189f8412c8d461e9f60040d4e82e682",
    "account.fe8a32370b794ea38d9aff5ecfe73b87",
    "account.890ae133f0824b54a763e37a15782e24",
    "account.f1142afa1d6b42fc92d25050dc1e0990",
    "account.6508f32e791f4aa8924c1400d03cbc9a",
    "account.a9296311fa2d4ee7970188d91f67518e",
    "account.def387af37d741639226fec88219cb15",
    "account.eabe8f6788d141a5b6c08970bdde16d6",
    "account.2e3bbcf7efe94a168f031292388ddecd",
    "account.b52eee4f21b747b8b42ca7988ac069a6",
    "account.8c7c1551a57044789774bd4c881139c6",
    "account.5d7edf162e5746798228e2a335d2232c",
    "account.7c4aaa130b904c5a99dabef3db7e38e1",
    "account.9e679592a50646e8a4fb11ac6ad27385",
    "account.eafcf05f51d944a2a749186f7cc095dd",
    "account.795f73d35570478fa02f8483ca2cd82f",
    "account.1b9c25bdf6244d7f8c0d435cbd5689d9"
  ],
  "common": {
    "isGame": 0.10000000149011612
  },
  "_D": "2026-06-29T04:33:41.734Z"
}
```

## 3. Parsed parquet tables

These come from `collect process`. The per-match positions file is written immediately; the aggregate tables (knocks, revives, etc.) are written at the end of a full process run.

### 3a. `positions/{matchId}.parquet`

Shape: 6,274 rows × 10 columns

**Columns:**

- `timestamp` (str)
- `account_id` (str)
- `team_id` (int64)
- `x` (float64)
- `y` (float64)
- `z` (float64)
- `health` (float64)
- `is_dbno` (bool)
- `is_in_blue_zone` (bool)
- `num_alive_players` (int64)

**First 5 rows:**

```
                  timestamp                                account_id  team_id             x              y            z  health  is_dbno  is_in_blue_zone  num_alive_players
0  2026-06-29T04:31:10.437Z  account.a6f52bee941a459f9817a4de75c3c547       21  572193.75000   99143.976562   998.143433   100.0    False            False                 95
1  2026-06-29T04:31:10.437Z  account.714c8d5f5e22408bafeab70b74b82266       22  726809.37500  330449.250000  3025.304199   100.0    False            False                 95
2  2026-06-29T04:31:10.448Z  account.eeb7bde7c98e4acaafaa16d99667f818       25  728104.56250  329707.875000  3025.304199   100.0    False            False                 95
3  2026-06-29T04:31:10.448Z  account.3603d34cf9cd45ffb9fef0523da6210c        9  474161.90625  365555.968750  3473.156982   100.0    False            False                 95
4  2026-06-29T04:31:10.448Z  account.6e34c6046d7b4defbc74ed63d17f7701        7  571639.93750   99133.195312   996.293823   100.0    False            False                 95
```

**Sample row (full):**

```json
{
  "timestamp": "2026-06-29T04:31:10.437Z",
  "account_id": "account.a6f52bee941a459f9817a4de75c3c547",
  "team_id": 21,
  "x": 572193.75,
  "y": 99143.9765625,
  "z": 998.1434326171875,
  "health": 100.0,
  "is_dbno": false,
  "is_in_blue_zone": false,
  "num_alive_players": 95
}
```

### 3b. `matches.parquet`

*(not yet written — process still running)*

### 3b. `roster.parquet`

*(not yet written — process still running)*

### 3b. `knocks.parquet`

*(not yet written — process still running)*

### 3b. `revives.parquet`

*(not yet written — process still running)*

### 3b. `kills.parquet`

*(not yet written — process still running)*

### 3b. `game_state.parquet`

*(not yet written — process still running)*

## 4. Collection queue state (from SQLite)

| Status | Count | % |
|--------|-------|---|
| `skipped` | 8,105 | 42.6% |
| `pending_meta` | 7,586 | 39.9% |
| `telem_fetched` | 2,121 | 11.2% |
| `processed` | 830 | 4.4% |
| `pending_telem` | 379 | 2.0% |
| **TOTAL** | **19,021** | 100% |


### Samples call history (most recent first)

| Date window | Returned | New | Called at |
|-------------|----------|-----|-----------|
| 2026-06-26 | 512 | 0 | 2026-07-09T05:55:43.085974+00:00 |
| 2026-06-27 | 1,207 | 0 | 2026-07-09T05:55:37.236361+00:00 |
| 2026-06-28 | 873 | 0 | 2026-07-09T05:55:31.253384+00:00 |
| 2026-06-29 | 513 | 0 | 2026-07-09T05:55:25.088770+00:00 |
| 2026-06-30 | 1,014 | 1,014 | 2026-07-09T05:55:19.240882+00:00 |
| 2026-07-01 | 977 | 977 | 2026-07-09T05:55:13.223188+00:00 |
| 2026-07-02 | 728 | 728 | 2026-07-09T05:55:07.250386+00:00 |
| 2026-07-03 | 572 | 572 | 2026-07-09T05:55:01.171268+00:00 |
| 2026-07-04 | 1,141 | 1,141 | 2026-07-09T05:54:55.213952+00:00 |
| 2026-07-05 | 811 | 811 | 2026-07-09T05:54:49.200570+00:00 |
| 2026-07-06 | 500 | 500 | 2026-07-09T05:54:43.055186+00:00 |
| 2026-07-07 | 987 | 987 | 2026-07-09T05:54:37.196436+00:00 |
| 2026-07-08 | 977 | 977 | 2026-07-09T05:54:31.282416+00:00 |
| 2026-06-17 | 836 | 836 | 2026-06-30T20:42:58.585322+00:00 |
| 2026-06-18 | 811 | 811 | 2026-06-30T20:42:52.650512+00:00 |
| 2026-06-19 | 575 | 575 | 2026-06-30T20:42:46.626546+00:00 |
| 2026-06-20 | 1,182 | 1,182 | 2026-06-30T20:41:40.047470+00:00 |
| 2026-06-21 | 1,154 | 1,154 | 2026-06-30T20:41:34.050027+00:00 |
| 2026-06-22 | 497 | 497 | 2026-06-30T20:41:27.844941+00:00 |
| 2026-06-23 | 1,286 | 1,286 | 2026-06-30T20:41:22.078630+00:00 |