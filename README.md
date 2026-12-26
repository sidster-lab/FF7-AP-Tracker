# FF7 Archipelago Tracker

A [PopTracker](https://github.com/black-sliver/PopTracker) pack for the Final Fantasy VII
Archipelago randomizer, with automatic map switching, item and check autotracking, and
region logic ported from the apworld.

![tracker](docs/screenshot.png)

## What it does

- **Automatic map switching.** The pack follows the field the player is standing in. The AP
  client publishes the current field name to Archipelago data storage; the pack translates it
  into a city and area and switches the matching tab.
- **Item and check autotracking.** Items appear as you receive them, checks are ticked off as
  you collect them, and locations that are not part of your seed stay hidden.
- **Region logic.** Access rules carried over from `__init__.py` and `rules.py` of the apworld:
  chocobo terrain, the Highwind, the Submarine with its Junon requirement, key items, town
  gating, the endgame squad gate and the four Huge Materia.
- **Area and city tabs.** Seven areas, 40 cities, 40 card images with the checks drawn on them.

## Numbers

| Thing | Count |
| --- | --- |
| Tracked items | 62 |
| Checks | 760 |
| Card images | 40 |
| Areas / cities | 7 / 40 |
| Item ID mappings | 62 |
| Location ID mappings | 855 |
| Shop slot mappings | 480 |
| Field name mappings | 349 |

## Requirements

- PopTracker **0.32.0 or newer**. Automatic map switching needs the `UiHint` interface,
  which arrived in 0.11.0; the card zoom used for the large images arrived in 0.34.0.
- Archipelago 0.6.x.
- The Final Fantasy VII apworld, at a version whose location and item IDs match this pack.
  See [Compatibility](#compatibility).

## Installation

1. Download the latest `ff7_ap_tracker.zip` from the
   [releases page](../../releases/latest).
2. Drop the zip into PopTracker's `packs/` folder. PopTracker reads pack zips directly; you
   do not need to unpack it. To edit the pack, unpack it so that
   `packs/ff7_ap_tracker/manifest.json` is a real file.
3. Restart PopTracker, or use **File → Open Package** and pick **FF7 Archipelago Tracker**.
4. Click the grey **AP** symbol at the top, then enter the server address, your slot name and
   the room password. The symbol turns coloured once you are connected.

## How the automatic map switching works

The chain has three parts, and all three must be present:

1. **The client** reads the current field name from the game (`_read_field_name` in
   `FF7Client.py`) and publishes it to Archipelago data storage under
   `Slot:<slot>:Current Map`. On the world map the value is the literal string `world`.
2. **The pack** subscribes to that key when you connect, receives the value on every change,
   and translates it with `FIELD_TO_CITY` into a city and with `CITY_TO_AREA` into an area.
3. **PopTracker** switches the tabs through `Tracker:UiHint("ActivateTab", name)`.

Both tables live in `scripts/autotracking/loc_data.lua` and cover 349 field names.

If the map does not follow you, the field name is not arriving. The **FF7 Locator** reads the same value straight out of the game process and
tells you what the client should be sending.

## The FF7 Locator

A small companion program that shows the current field and the card matched to it. Useful as
a check when the automatic switching looks wrong, and as a way to see what the client reads.

```text
Field: crcin_1  ->  Card: t_West_Continent_Gold_Saucer_Area
```

Build it into a standalone exe with `tools/locator/build_exe.bat` (needs Python and,
on first run, an internet connection for PyInstaller). Or run it directly:

```bat
python locator.py
python locator.py --interval 0.25
```

## Region logic

The rules are ported from the apworld and live in `scripts/logic.lua`. What they model:

- **Terrain:** Green Chocobo for mountains, Blue for open ocean, Black for both, Gold for
  everything, the Highwind for both. With `progressive_chocobos` enabled, four copies of
  Progressive Chocobo replace the four colours and the same ladder applies.
- **The Submarine** needs a mountain crossing as well as the item, because it is parked at
  the Junon dock. Without that, a seed can strand the player holding a submarine they cannot
  board.
- **Town gating,** when the option is on, requires the matching area key in addition to the
  terrain gate.
- **The endgame** needs the Highwind, the six story characters by name, and all four Huge
  Materia; the weapons additionally need a squad of at least two recruits.
- **Single checks** with their own requirement: the Kalm trades (Guide Book, Earth Harp,
  Desert Rose), the Leviathan Scales checks, and the two checks that want Tifa or Yuffie.

Linear mode is not modelled: the apworld has no region rules there, it only pins the Midgar
items early, so every check counts as reachable.

## Options

The pack reads your seed options from `slot_data` when you connect and sets four switches
accordingly. Without a connection you can flip them by hand in the Settings row:

| Switch | Effect |
| --- | --- |
| Free Roam | Enables the area logic. Off means linear mode, where every check counts as reachable. |
| Town Gating | Adds the area keys to the town entrances. |
| Progressive Chocobos | Switches the chocobo rules from four colours to the progressive ladder. |
| Weapon Checks | Adds the Ultimate Weapon route into the Ancient Forest. |

The active location list is taken from the server, so locations that are not in your seed and
shop slots that your seed did not use are hidden automatically.

## Compatibility

This pack was built against the item and location data of the FF7 apworld shipped at the time
of writing. Item and location IDs are what the mappings depend on, so an apworld that renumbers
or renames them will need the pack rebuilt. The generator for that is in
[`tools/build`](tools/build).

Known gaps:

- The apworld's shop slot grid generates location IDs from 320128 upward; this pack uses the
  same rule, so a seed with a different `shop_slots_per_shop` still lines up.
- The `Shop Checks` and `Gold Saucer` options do not remove checks from the display on their
  own; the server's location list handles that when connected.

## Repository layout

```text
ff7_ap_tracker/           the pack itself, this is what goes into PopTracker
├── manifest.json
├── items/                item definitions, settings switches
├── locations/            checks with their access rules and card positions
├── maps/                 card definitions
├── layouts/              how items and cards are arranged
├── images/               item art, card images
└── scripts/
    ├── init.lua
    ├── logic.lua         access rules
    └── autotracking/     ID mappings and the map switcher

tools/
├── locator/              the location indicator (optional)
└── build/                generators that rebuild the pack from apworld data
```

## Rebuilding from a new apworld

If the apworld changes, drop the new `data/items.json`, `data/locations.json`,
`data/shops.json` and `data/field_pickup_flags.json` into the build tool and run it. It
regenerates the item and location mappings, the shop data and the tables. See
[`tools/build/README.md`](tools/build/README.md).

## Credits

- Item and location data, region rules: the FF7 Archipelago apworld authors.
- Card art and item art: supplied by contributors. Final Fantasy VII and its artwork belong
  to Square Enix; this pack is a fan work and ships no game assets beyond what contributors
  provided.

## Licence

MIT for the code and the pack structure, see [LICENSE](LICENSE). Game imagery keeps its
original rights.


## Notes

Im Lazy so thx to Claude for Doing the Coding for Me :-D 