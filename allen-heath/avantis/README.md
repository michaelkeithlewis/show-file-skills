# Avantis show files

Notes on Allen & Heath Avantis and Avantis Solo show files (`.tar.gz`, firmware 1.x and 2.x), and on
converting shows between Avantis and dLive. Everything here was worked out on real consoles: an Avantis
Solo on firmware 2.01 and a dLive S3000 on firmware 2.12, with Avantis Director and dLive Director to open
and check each result.

This folder is documentation only for now. The format notes come from Konverter Konrad, a browser tool
that converts Avantis and dLive shows in both directions (CLAP! Audio Toolbox, toolbox.clap-live.de).
A Python port of the reader, the writer and the converter will follow in this folder.

## What is documented

| File | Content |
|---|---|
| `references/FORMAT.md` | Archive, show versions (Bridge-4, Bridge-5), scene files, section chain, name and colour blocks |
| `references/mixer.md` | Mixer config, bus budget, mixer sections (input, FX return, mix), send rows, FollowPan |
| `references/processing.md` | Processing sections on Bridge-4 (filter coefficients) and Bridge-5 (parameters), models |
| `references/patch-and-io.md` | Channel mapper, socket families, preamps, trim, strip types, surface banks |
| `references/translate-dlive.md` | What maps between Avantis and dLive, what gets lost, FX type IDs |
| `references/console-safety.md` | Console limits by firmware and dPack, file names, crash causes, test workflow |
| `references/settings-and-surface.md` | Talkback, signal generator, PAFL, AMM, metering, gangs, layers, soft keys (markcarlberg) |

## How Avantis differs from dLive in one table

| | Avantis / Solo | dLive |
|---|---|---|
| Show version (`Show/Version.dat`) | `Bridge-4` (FW 1.x), `Bridge-5` (FW 2.x) | `13` (FW 1.x), `14` (FW 2.x) |
| Input channels | 64, 96 with FW 2.0 + dPack | 128 |
| Buses | 42, 56 with FW 2.0 + dPack (incl. LR and PAFL) | 64 (incl. main and PAFL) |
| Mono and stereo bus ways | 38, 52 with dPack | 60 |
| Buses per type | 16 at most | 32 at most |
| FX engines | 12 | 16 |
| Ultra FX / AHFX | 8, only with the RackUltra FX card (needs FW 2.0 + dPack) | 8 AHFX built in |
| DCAs | 16 | 24 |
| Filter storage | Bridge-4: biquad coefficients. Bridge-5: parameters like dLive | parameters |
| Show file name on the console | 14 characters before `.tar.gz`, no underscores | see `allen-heath/dlive/` |

## Safety

The format is not documented by Allen & Heath. Never load a generated file straight into a console. Open it
in Avantis Director, check it, save it from Director, and load only that save. Do the first load at prep,
never at the show, and keep a known-good show on a USB stick. `references/console-safety.md` has the
details.

## What we know

- Bridge-4 and Bridge-5 shows written by Konverter Konrad opened in Avantis Director and loaded on an Avantis Solo at firmware 2.01. Bridge-4 on firmware 1.x is not console-tested here.
- Avantis Director does not open a show name longer than 14 characters before `.tar.gz` (`references/console-safety.md`).
- A FollowPanSettings block that does not match the bus config crashes Avantis Director on load (`references/mixer.md`).
- dLive to Avantis and Avantis to dLive translations loaded on an Avantis Solo (FW 2.01) and a dLive S3000 (FW 2.12) (`references/translate-dlive.md`).
- Avantis Director V2.01 offline, one change per save (values in `Show/Scenes/StageBoxScene65535.tar.gz`, the `.dat` inside):
  - PEQ width is a u16, high byte the 25-step width index, low byte a fraction between steps; the screen shows only the step. Ch 1 band 2: 0.85 oct `08 2E`, 0.6 oct `0D 00`, 0.45 oct `10 65`, 1/3 oct `12 61`. Whether the DSP uses the fraction is not tested.
  - The file holds 16 `FX Manager NN` records, but Director offers 12 standard racks (FX returns 1-12, FX sends 1-8), so records 13-16 go unused. A rack record runs `05 02 00`, the FX type (00 Empty Rack, 03 SMR Reverb), then an 18-character name, space-padded, then `00 7C 00 7C 00`. Store New capped a 26-character name at 18 (`ABCDEFGHIJKLMNOPQR`); a recalled preset stored as "Chamber Small" plus five spaces.
  - Show names: the Store Show keyboard stops at 16 characters. Shows named with 15 and 16 characters stored, recalled and showed in full under Utility > Status "Last Show". The name is only the file name; it is not inside the show. `references/console-safety.md` still says 14 and is left as it is.

### Contributor notes, proven 2026-11-01 to 2026-12-06

- Avantis Director V1.30 offline: mono groups + FX sends + auxes + matrices (a stereo bus counts 2), plus 2 for each PAFL past the first, must total 38 or fewer, with LR on top. A layout over that budget was not kept (Director loaded the blank's buses); the same show re-planned to 38 legs loaded with every named mix on its bus (Mixer Config page and loads, 2026-12-03).
- Avantis Director V2.02 offline shows the same 38-leg counters, caps FX sends at 12, and loaded a 52-leg-plus-LR layout (load, 2026-12-03).
- The Recall Filter is one byte per item with a filter-set flag at 0x146; Director writes the header's bus-configuration copy only beside a filter. Scene records are 456 bytes on V2.02 and 432 on V1.30; the Global Scene Safes files (V2.02 85,145 and 280 bytes, V1.30 76,912 and 278) use the filter layout (Avantis Director V2.02 and V1.30, one-item saves, 2026-12-02 and 12-03).
- A written 35-scene show loaded in Director V2.02 with each scene's filter page as written, and resaved byte for byte (load and resave, 2026-12-03).
- A recall with the filter open moves each input's patch and each FX rack's type; input stereo stays show-wide (Avantis Director V2.02, scenes stored, recalled and saved, 2026-12-06).
- `Embedded Scene Recall` is a scene's last block: `01`, scene u16 BE, delay u16 BE in 1/256 s, unit; header byte 0x147 is 1 on scenes that hold it (Avantis Director V2.02 save, 2026-11-12).
- `DCA Levels and Mutes` records are `[mute][fader to zero][s16 level]` (Avantis Director V2.02, one-change save, 2026-11-12).
- In LCR mode an input's main section +0 is the C assign, and there is no per-input C level byte, so +9..10 is not one (Avantis Director V2.02 saves, 2026-11-12).
- Soft key records for Mute, PAFL, Tap Tempo, Scene Go, Talkback and Mute Group keys (Avantis Director V2.02, three saves, 2026-11-12).
- A cue list is `<name>.cue` plus `Cuelist.dat` (`01`, a u16 LE per cue); a cue is its slot less one (Avantis Director V2.02 save, 2026-11-12).
- Director's own store zeroes padding after name NULs and a few spare bytes, so a store of the unchanged factory show shows them as differences (Avantis Director V2.02, 2026-11-12).
- Output source type `1B` (Mono Wedge) takes index 0 only: `1B 00 01` stopped Director at recall with "SourceType out of range: Type 27, Num: 1" (Avantis Director V2.02 load, 2026-11-06).
- `Ultra FX Send Mixer` (1 + 8 x 29 bytes) and `Ultra FX Return Mixer` loaded as written: a send at -0.1 dB and a return at -7.3 dB read back (Avantis Director V2.02 load, 2026-11-04).

- `Channel Mapper` records 320-351 are the Virtual SoundCheck active bytes, 352 the port and socket range, 545-802 the mixes' external inputs, 803-858 the mono group insert returns, 1238-1241 Talk to PAFL (`references/patch-and-io.md`; field order checked against real shows, converted shows loaded in Director, 2026-11-01).
- The Avantis Dyn8 unit block holds the dLive fields in another order (`references/patch-and-io.md`; Director loads both ways and a 12 of 12 round trip, 2026-11-01).
- Output patch, inserts, Dyn8 units and side chain filters translate both ways (`references/translate-dlive.md`; Director loads, 2026-11-01). Not console-tested.

## What we don't know

- Compressor model 10: these notes call it CompStortion, and the dLive notes call it the Distressor (`../dlive/references/format-processing.md`). The byte layout is not compared yet.
- The Bridge-5 UFX send and return row format.
- The Gated Echo FX type id on Avantis (0x17 is unconfirmed).
- The flag at bytes 617-618 of the compressor block (`references/processing.md`).
- Avantis firmware other than 2.01, and shows from an Avantis (not Solo) surface.
- Version.dat: markcarlberg's notes list `Bridge-3` for desk firmware V1.20-V1.25 and tie `Bridge-4` to Director V1.30 and `Bridge-5` to V2.01; `references/FORMAT.md` says Bridge-4 is firmware 1.x and Bridge-5 firmware 2.x and has no Bridge-3. A Bridge-3 show loaded in Director would settle it.
- Frequency law: a contributor reading says `4 x 2^(raw / 4608)` exactly (save-proven on the SQ); `references/processing.md` uses the fitted `3.990373 x 2^(code / 4606.26)`. Both agree within display precision; a 20 kHz word on Avantis would tell them apart.
- PEQ width: a contributor reading says the width is a code byte (0-24) plus a fraction byte the desk ignores; `references/processing.md` reads a u16 Q code with a fitted Q table. Needs a save that settles it.
- Bridge-4 shelves: a contributor reading puts the first-order corner at `c x tan(pi f / fs)` with c = pi (LF) or 0.318 (HF); `references/processing.md` has the fitted factor 3.04. Needs a save that settles it.
- Bridge-4 chain length: a contributor reading says the u32 just before the first block is the chain's length on every family; `references/FORMAT.md` says Bridge-4 has no such field. Needs a check on a Bridge-4 save.
- Show name length: a contributor reading says Director lists a show by the first 16 characters of the file name and a longer name fails to recall with "Show not found"; `references/console-safety.md` says 14 characters. Needs a save that settles it.
- FX racks: a contributor reading lists `FX Manager 01-16` with an 18-byte name at [4..21]; `references/FORMAT.md` says 12 racks and a 20-byte name. Needs a save that settles it.
- FX type IDs: a contributor reading gives dLive the standard SQ numbering (Reverb 02, SMR Reverb 03, Room 05, Gated Verb 0E, Bucket Brigade 22, Echo 24) and Avantis Bucket Brigade 0x15; `references/translate-dlive.md` has SMR Room 3 on dLive, 14 as Gated Echo, and no BBD on Avantis. Needs a save that settles it.
- GEQ bytes 617-618: a contributor reading names [617] the GEQ out switch and [618] the slot (0 GEQ, 4 NEQ12); slot codes 1, 2 and 3 also occur on shaped or switched-out GEQs and are not named.
- Bridge-4 GEQ band Q away from flat (Q 4.33 flat, narrowing as gain rises); Bridge-3 GEQ preset recall on V2.01.
- MixConfig [11] as the PAFL count (save-proven on dLive only), and which two buses the desk keeps back from the 56 (54 is not recall-tested).
- Main section +7 (LCR switch candidate) and +9..10 (C level candidate); which `Mix Mixer` main record is which in a four-mono-main LCR+ show.
- The AES outputs' sockets, and which rear sockets Local 13-16 are.
- Which physical I/O Port each `Port B` head-amp slot is; whether Virtual SoundCheck port byte 0 is I/O Port 1 (`Channel Mapper` record 352, 0 in every show seen).
- Peak Limiter 76 attack and release and Mighty release laws; the OptTronik emphasis filter; the low pass key filter's shelf state.
- Dual Expander fields; a Ducker threshold moved off its preset.
- Mix insert In switch; Main 03/04 insert records; a stereo mix on an FX rack.
- The Dyn8 side chain source strip type on Avantis (0 in every show seen); DEEP preamp model blocks; Source Select Controllers; `Output Socket Polarity`.
- Ultra FX send masters and return fader and mute.
- The second PAFL's fields in `PAFLSettings.dat` ([21..41] look like a copy); fields [1], [7], [8], [45].
- AMM per-input priority and chair, byte [539] (moves with Chair Sensitivity and Duck Level); the signal generator Sine code (0 by elimination); meter attack and release laws; `MeteringSourcesGlobal.dat`; RTA.
- Whether `Talkback.dat` gives FX sends legs: a change of FX send count moved no talkback line.
- Layer kinds 0D and 0E; soft key contents.
- Input source types for FX returns and FX sends as key sources (no code seen).

## Session notes

*Add a dated line here after every session: `YYYY-MM-DD, firmware, what you found.`*

2026-10-30, Avantis Director V1.30 and V2.01: field map additions contributed by markcarlberg (pull request #2), merged into `references/` under "markcarlberg, pull request #2" headings.

2026-11-07, Avantis Director V2.01 offline: one-change saves settled the PEQ width coding, the FX rack count and name length, and the 16-character show name limit.

2026-12-06, Avantis Director V1.30 and V2.02 offline, contributor notes: Recall Filter and Global Scene Safes, what a recall moves, the V1.30 bus budget, Embedded Scene Recall, DCA, LCR, soft key and cue list records, from one-change saves, recalls and loads.

2026-11-01 and 2026-11-02, Avantis Director and dLive Director V2.12 offline: Channel Mapper gaps (Virtual SoundCheck bytes, mix external inputs, Talk to PAFL), the Avantis Dyn8 block order, and the translation of output patch, inserts, Dyn8, side chain filters, talkback, PAFL and Virtual SoundCheck. Director loads and round trips; preamps on I/O Port boxes, talkback, PAFL and Virtual SoundCheck still need a console.

## Credits

The Avantis notes are by [Stefan "Hedde" Hettenbach](https://www.instagram.com/stefan_hettenbach/) (Clap! Live Solutions, Mannheim), from his Avantis and dLive converter. Full list: [Contributors](https://github.com/michaelkeithlewis/show-file-skills#contributors).

Cross-desk format notes in this folder are by [markcarlberg](https://github.com/markcarlberg). Full list: [Contributors](https://github.com/michaelkeithlewis/show-file-skills#contributors).
