# dLive show files

Read and write Allen & Heath dLive show files (`.tar.gz`, firmware 2.x, show Version 14) without dLive Director
open. This folder is a Claude Code skill (`SKILL.md`) and a set of plain Python scripts you can run yourself.

To use it in the browser instead, go to [idontownapc.com/dlive](https://idontownapc.com/dlive): the same code, with a console view.

## What it does

- Names, colours, stereo pairs, group, DCA and main assigns from a plan.
- The full patch: input sources A-D, every output socket, insert returns, FX rack inputs, virtual soundcheck.
- Mixer config changes (bus counts) the way Director does them, including scene safes.
- Mix masters and sends: IEM mixes, wedges, FX sends, matrix sends.
- Input processing: read it in Hz, dB and ms, reset it to Director's defaults, or copy it from another show by
  instrument.
- FX rack, UltraFX and Dyn8 units: read their programs, parameters, sends and returns.
- MixRack preamps (gain, pad, 48V), SoftKeys, multifunction macros, the surface fader layout.
- Stored scenes: list them, or drop them and keep only the live state.
- A validator (`dlive_lint.py`) to run before a show goes near Director or a console.

## Requirements

- Python 3.9 or later (a current patch release; tested on 3.12). Standard library only.
- dLive Director in the version that matches the console firmware, to open and re-save every result.
- Your own show files. This folder ships none.

## Quick start

```
cd allen-heath/dlive/scripts
python3 dlive_lint.py "My Show.tar.gz"                       # check a show
python3 dlive_proc.py table "My Show.tar.gz" --ch 1-24       # processing, one line per channel
python3 dlive_patch.py dump "My Show.tar.gz"                 # the patch
python3 build_show.py ../examples/build_plan.json "Template.tar.gz" "New V1.tar.gz"
python3 dlive_mix.py reconfigure "New V1.tar.gz" "New V2.tar.gz" sAux=10
python3 dlive_patch.py apply "New V2.tar.gz" ../examples/patch.json "New V3.tar.gz"
python3 dlive_mix.py apply "New V3.tar.gz" ../examples/mix_plan.json "New V4.tar.gz"
python3 dlive_scenes.py drop "New V4.tar.gz" "New V5.tar.gz"
python3 dlive_lint.py "New V5.tar.gz"
```

Then open the result in Director offline, check it, and save it from Director. Load only Director's save on a
console. `references/console-safety.md` has the full risk write-up and the console recovery steps.

The examples in `examples/` are synthetic (a made-up band). Each script's docstring has its exact JSON shape.

## Layout

- `scripts/`: the tools. `dlive_mix.py`, `dlive_patch.py` and `dlive_scene.py` are also the libraries the others
  import. `fx_tables.json` holds Director's FX parameter tables; `input_defaults.json` and `section_lengths.json`
  hold format constants.
- `references/`: format notes for every section the tools touch, how the format was decoded, a safety write-up,
  and how to build a show from an input list (`show-maker.md`).
- `references/editor-acceptance.md`: what Director accepts, refuses or silently drops when it loads a generated archive.
- `examples/`: synthetic plans.

## Status

Proven:
- Every structure the writers produce was checked byte for byte against Director V2.12's own output (mixer config
  change, IEM sends, patch, scene safes, SoftKeys, layout, no-op round trips).
- Script-written shows have loaded in Director and been edited there.
- `dlive_lint.py` passes Director-saved shows with 0 errors and caught 18 of 18 deliberately corrupted files.
- Dropping stored scenes: a real show with 9 stored scenes, written again without them, recalled in Director 2.12 with no error, no scenes listed, and the same I/O page, DCA names and mix names (2026-10-31, `references/field-notes.md`).

Verified for this release:
- Every `.py` file compiles (`python3 -m py_compile`).
- The chain in "Quick start" ran on a copy of the A&H factory FoH show (Director 2.12) with the example plans:
  build, reconfigure, patch, mixes, preamps, drop scenes, then `dlive_lint.py` with 0 errors. `dlive_proc.py`,
  `dlive_fx.py`, `dlive_ears.py`, `dlive_patch.py dump` and `dlive_scenes.py dump` read the result.

Not covered:
- Show formats before Version 14 (firmware 1.x). The tools refuse them.
- Writing main modes other than LR (the bus count reads them).
- Some SoftKey types, some compressor-model fields (Amp76, Distressor), PEQ types 5-9. See `references/`.
- Older-format stored scenes: the patch tool skips them and says so. Drop them (`dlive_scenes.py`) or let
  Director convert them.

Not affiliated with Allen & Heath. dLive is a trademark of Allen & Heath. The file format was decoded by hand
and is not documented by the manufacturer. Check every show before it goes near a console. No warranty. Part of
the dLive field map credits github.com/jaylenjinx/dlive-show-editor.

## What we know

### Contributor notes, proven 2026-11-01 to 2026-12-06

Each line was proven in dLive Director V2.11 offline unless it says otherwise.

- Head amp gain is a 16-bit big-endian word in 1/256 dB: a stored 15.31 dB showed as 15 (one-change save, 2026-10-31). This settles the preamp line under "What we don't know" against the whole-dB reading.
- A scene that blocks one Recall Filter item differs from one that blocks nothing by that item's one byte (00 to 01), the filter-set flag at 0x146 and the scene-name digits at 0x08-0x0A (one-item scene saves).
- The surface half (`SurfaceSceneNNN.dat`, 51,766 bytes) has its own 0x146 flag. It holds only SoftKeys, MIDI, Surface I/O, surface controllers and part of the Other tab; no strip item moves it (one-item saves).
- `StageBoxSceneSafes.dat` (122,093 bytes) and `SurfaceSceneSafes.dat` (580) use the Recall Filter layout 0x147 bytes earlier, 1 meaning safe (five Global Scene Safes saves).
- Other tab rows sit at scene bytes 0x1C9E7-0x1CA1A: Talkback Groups 0x1C9EB-0x1C9F6, Talkback Current Groups 0x1C9F7, Talkback HPF 0x1C9FC, FX Global Tap 0x1CA00, AMM 0x1CA02, RTA Control 0x1CA17, FX Global Key/Scale 0x1CA18, PAFL Name and Colour 0x1CA19-0x1CA1A. Strip Assigns, Surface Illumination and Soft Rotaries are in the surface file (ten saves).
- An input's Recall Filter record is 521 bytes from 0x157: Level 0, Mute 1, Pan 2, group assigns 3 + slot, FX and aux sends 67 + 3 x slot, matrix sends 259 + 3 x slot, Main On 451, IEM/Wedge 452, DCAs 453-476, Mute Groups 477-484, UFX sends 485-508, Name and Colour 509, Trim 510, Direct Out 519, ABCD 520 (one-item saves). The send bytes are one triplet per slot, stride 3; the readings in `references/` that differ predate these saves.
- A mix's Recall Filter record is 518 bytes and the first starts at scene byte 0x105D7 (filter data offset 66,688), in pool order: Level 0, Mute 1, Pan 2, Name and Colour 509, Ext In Trim 510, Insert 511, PEQ 512, Comp 513, Delay 514, NEQ 515, Source Point 516, Group-to-Group Source Point 517 (saves on four bus configurations).
- FX returns are 510-byte records from 0x189C7 (40 records); FX units at 0x18757 + 2n and +1; FX sends 37 bytes each from 0x18777; UFX units at 0x1CD0B + 2n; UFX sends 37 bytes each from 0x1CD1B; DCAs 3 bytes each from 0x1C987; mute groups 3 bytes each from 0x1C9D0 (scene saves).
- Scenes written with their filters loaded as written and resaved (two 36-scene shows, loads and resaves), and a blocked Level held across a recall.
- A dLive scene keeps its own channel names, and a recall puts them back (an 8-scene show, each scene recalled and read on the Processing page).
- A recall with the Recall Filter open moves an input's patch (`Channel Mapper`) and an FX rack's type and parameters. The input stereo setting is not in a scene: a recall leaves a pair stereo (scenes stored before and after a change, recalled and saved).
- `MixConfig.dat` [8] 05 is Main 5.1 Surround; 06 LCR+ is file-identical to LCR. A written file of each loaded (saves 2026-11-08, loads 2026-11-10).
- FX Manager bytes 22-23 are Wet and 24-25 Dry, `0x8000 + 256 x dB`, Off `0000`, default `7C00` (one-change saves and a reload).
- A channel insert pointing at an FX rack loads: return `1C 00 2(k-1)`, the rack's input records play the insert send, and the rack shows the channel In (load).
- `Output Socket Polarity` is 481 bytes (version 2), one byte a socket, MixRack Local outs 1-3 at [1]-[3]; `Surface Output Socket Polarity` is 303 bytes with surface Local outs 1 and 8 at [1] and [8]. DX and I/O Port outputs cannot be saved offline (one-change saves).
- DCA and MCA spill settings are fields 28-34 of the second line of `BankSwitcher.dat`: Spill Active 28, Order 29, Layout 30, banks 31-33, Right to Left 34 (one save a field).
- `AHFX Send Mixer` is 297 bytes (1 + 8 x 37), and its master at record +0 shows as the UFX send level; the `AHFX Return Mixer` return fader sits at the legs' main section +3 (load).

## What we don't know

markcarlberg's notes on show Versions 11-14, settings files, talkback groups and actions are in
`references/format-versions.md`, and the Dyn8 word laws in `references/format-fx.md`. Where his readings disagree
with a save-proven fact here, the repo fact stands until a save settles it:

- Preamp gain: a contributor reading says the MixRack preamp block holds a u16 gain / 256 in a 5-byte block; `references/format-processing.md` says one whole-dB byte (`01 | gain | pad | 48V`, default 27 dB). `references/format-processing-surface.md` reads the same bytes as s16 dB x 256. A save with a fractional gain would settle it.
- Compressor model 10: a contributor reading calls it CompStortion; `references/format-processing.md` calls it the Distressor, with byte 58 as the ratio switch. The Avantis notes list the same naming question (`../avantis/README.md`).
- Mix Mixer group rows: a contributor reading says the last byte after the group-to-group bytes is the group's Grp To Grp send point (`03` Post Delay, `02` Post Comp); `references/format-mixconfig.md` says it is the main assign, default 3. Needs a save that settles it.
- Version 11 gate (25 bytes) and the V11 and V13 compressor fields past byte 18.
- `Channel Mapper`: the gap between the VSC banks and the Insert A table; output records 32-96 and those past DX 1/2; source types `07`-`0B` as input sources.
- Whether the output patch ends at record 639: Dyn8 inputs at 584 + u would run past it for high unit numbers.
- Preamp labels `StageBox TSnake Analogue Input, Number 01-64` (read as DX 1/2 1-32, DX 3/4 33-64) and `StageBox Port B TSnake Analogue Input, Slot 1-3` are unconfirmed; an I/O Port with a DX Link card is read as keeping its stage box's preamps in `StageBox Port B Analogue Input, Slot n, Number NN`, unconfirmed.
- `PAFLSettings.dat` [87..90] Mains To PAFL, placed by value only.
- An FX send's kind in talkback groups; the stereo aux, main and matrix insert send codes beyond what files show; mute groups' 4-byte record contents beyond the engaged flag.
- Dyn8 dynamic EQ cut/boost step to ratio values.
- Whether the MixRack model is in any file (`SouthConfig*` is the candidate).

## Session notes

*Add a dated line here after every session: `YYYY-MM-DD, firmware, what you found.`*

2026-10-30, Director 2.12 and console saves, 42 real shows: 39 file names fit 16 characters, 13 sit at exactly 16, and some are cut mid-word at 16. The 3 over 16 are 2 tars from a Mac user and 1 console tar, and none of the 42 stores the name inside, so `dlive_lint.py` warns and does not fail.

2026-10-30, Director V1.9x to V2.11: version 11-14 field notes contributed by markcarlberg (pull request #2), in `references/format-versions.md`.

2026-10-31, Director 2.12 (Windows 11): show files named with 9, 14 and 16 characters recalled, and one named with 28 characters failed with "Show not found". A real show with 9 stored scenes, written again without them, recalled with no error and listed no scenes. Ported to `references/field-notes.md`.

2026-08-23, Director V2.12, a re-saved archive recalled, System Status named the show and the exported tree matched the desk archive in all 184 files. Director shows its previous session when it opens a new file, so check the show name first (`references/editor-acceptance.md`).

2026-08-24, Director archives (218 counted), 81,111 name slots hold a bare number and 79,560 of them equal their own channel number. The factory default show holds socket records for inputs 1 to 64 only, so 128 channels written with 48V on came back with 64 on.

2026-09-01, Director archives, stereo inputs are held two ways: a gang table in the scene and an input stereo setting held at archive level outside every scene. The factory default show ships its last five input pairs as stereo.

2026-12-06, Director V2.11 offline, contributor notes: Recall Filter and Global Scene Safes layouts, what a recall moves, head amp 1/256 dB, FX rack Wet and Dry, output polarity and spill fields, from one-change saves, recalls and loads ("What we know").

## Credits

The scene safes map is by [Stefan "Hedde" Hettenbach](https://www.instagram.com/stefan_hettenbach/) (Clap! Live Solutions, Mannheim). Full list: [Contributors](https://github.com/michaelkeithlewis/show-file-skills#contributors).

Cross-desk format notes in this folder are by [markcarlberg](https://github.com/markcarlberg). Full list: [Contributors](https://github.com/michaelkeithlewis/show-file-skills#contributors).
