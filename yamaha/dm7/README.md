# Yamaha DM7

Covers DM7 and DM7 Compact. File extensions: `.dm7f` and `.dmxf`.

## Tooling

- [`scripts/yamaha_tool.py`](../scripts/yamaha_tool.py) reads both models with `show`, `check` and `ports`.
- On a DM7 at firmware V2.01 only, the same script writes with `rename`, `colour`, `fader`, `on`, `hpf`, `patch`, `preamp` and `apply`.
- `show` prints "Writes open for this file". Trust that line over this page.
- Format notes: [`references/FORMAT.md`](../references/FORMAT.md), sections 4, 5 and 6. Skill: [`SKILL.md`](../SKILL.md).
- Open every written file in DM Editor and save it there. Load only that save on a console.
- Contributed field maps (not used by the script): [`references/dm7-fields.md`](../references/dm7-fields.md) and [`references/premium-rack.md`](../references/premium-rack.md).

## What we know

- The header model is `DM7` on both models. `ProjectInfo` tells the models apart: `ProductSubName` is `DM7` or `DM7C` (BB-DM-MODEL).
- Writes are open only when `ProductSubName` is `DM7` and the firmware is V2.01.
- DM Editor 2.0.1 showed every written value. The re-save matched 208 items with 0 mismatches (BB-DM-LOAD, BB-DM-RANGE, BB-DM-ORDER).
- Names: DM Editor shows 8 characters, so `rename` writes at most 8.
- Faders take any 0.01 dB from -138 to +10 dB. HPF takes any 0.1 Hz from 20 to 2000 Hz (BB-DM-RANGE).
- Patch writes take none, OMNI 1 to 32 and DANTE 1 to 144. The tests wrote OMNI 9, 13 and 14, DANTE 5 and 144, and none.
- A head amp change goes to the port the channel is patched to at that moment (BB-DM-ORDER).
- The schema changes with firmware. The `Mixing` section is 308,622 bytes at V1.53, 309,618 at V1.73 and 310,514 at V2.01.
- Real DM7 shows at V1.53 and V1.73 walk to their exact end and rebuild byte for byte (BB-G2-WALK).
- DM Editor loads a file whose entries changed compressed size, and rejects a broken zlib stream (BB-G2-ZLIB).
- DM Editor 2.0 controlled saves (markcarlberg, pull request #2) placed the patch codes for OMNI, Dante, direct outs, mixes and Premium and EQ rack insert slots; the eight dynamics types and their parameter words; the tap point codes; send, pair, FIXED bus, DCA, mute group and channel link fields; monitor, cue, talkback and oscillator fields; and the output delay pool (`references/dm7-fields.md`).
- The FET Limiter time laws were proven at both ends: attack µs = 800 - 10 x index, release ms = 1100 - 10 x index (controlled saves, `references/dm7-fields.md`).
- Each `.bup.old` holds the same data as its `.bup` from byte 72 on after a DM Editor 2.0 save, under its own save id (controlled saves).
- A file that keeps the template's save ids loads and re-saves in DM Editor 2.0 (load test).
- U76 and Opt-2A parameter words were pinned by controlled saves; MBC4 by four controlled saves and a load (`references/premium-rack.md`).
- Confirmed 2026-10-31 in DM Editor 2.0.1 (DM7 V2.01): the +48V master is `Unit.48VMaster` in the Setup entry (`SetupBackupFile.bup`). Setup > General "+48V Active" off and on, each saved with Save As, read 1, 0, 1. DM Editor loads the Setup entry only with "Load with System Setting". A file with the master off and 48V on OMNI 1 and 2 showed General +48V Active off and +48V lit on the CH 1 channel bar (BB-DM-MASTER).
- DM7 Editor 1.7 controlled saves (V1.73 layout): Legacy Comp ratio inf = 255; Diode Bridge ratio steps 1.5 to 20:1 = index 0 to 6; FET Limiter word 6 = 10 x (input dB + output dB); mix, matrix and stereo insert send kinds 0x13E, 0x140 and 0x142; the Rev. HD Hall word laws including the reverb time index; delay times in ms x10; An. Delay Modern's delay curve (`references/dm7-fields.md`).
- The DM7 Editor V1.7.5 offline does not respond to the +48V and phase buttons, so neither can be set or captured offline. Proven by repeated clicks with before and after screens (2026-08-03).

### Contributor notes, proven 2026-11-01 to 2026-12-06

- With the Rack Allocation recall safe on (`SET/RackAllocation/RecallSafe.On`), a recall leaves each input's insert return patch and the OMNI OUT port that plays its insert send at their previous values; with it off the same recall moves both (DM Editor 2.0, a two-scene file recalled, saved and compared, the safe the only change, 2026-12-06).
- With that safe on, a recall changes an effects rack's settings but not its type: a rack stayed a Stereo Delay where the scene held a Rev. HD Hall; with the safe off it became the Rev. HD Hall (DM Editor 2.0 recalls, saved and compared, 2026-12-06).
- A recall moves each input's patch and Rio head amp and every Dante output that plays a mix or matrix, with the Rack Allocation safe on (DM Editor 2.0 recall, saved and compared, 2026-12-06).
- A scene's FOCUS switch is `Scene/Focus.On` (0 recalls everything); each strip row has its own `Focus.On`: row off recalls nothing, row on recalls its lit cells, ALL the whole strip (DM Editor 2.0, one-change saves and recalls).
- Input FOCUS buttons set these cells: Patch `ChannelPatch`, Name `ChannelName`, HA `HeadAmp` gain, MS decode and phase, D.Gain `ChannelGain` and `Phase`, EQ `Filters`, `EQ`, `EQTheatreSelect` and `Proc`, Fader `Fader`, CH ON `ChannelOn` (DM Editor 2.0, one button lit per strip, saved).
- The scene list lamp word `Scene/Focus/DM7.Target` uses two bits a lamp: HA 0x0C, In Patch 0x30, Out Patch 0xC0, In 0x300, Out 0xC00, DCA 0x3000, Others 0xC000 (DM Editor 2.0 saves).
- Device Mount writes `IOUnit[n]` with `DeviceLabel`, `DeviceMount` 1, `InPortNum`, `OutPortNum`, `MeterType` and `ModelName`; `OutPortNum` is the box's inputs sent on Dante (DM Editor 2.0, one mount a save).
- The Dante patch's unit field is the unit's place in the mount list, from 1: DANTE 65 from the fourth unit's input 1 wrote 0x44004000 (DM Editor 2.0 save). This settles the "unit + 1" line under "What we don't know".
- PORT TO PORT writes the input port's own code on the output: OMNI OUT 5 from OMNI IN 3 wrote 0x01401002 (DM Editor 2.0 save).
- USB program change Tx and Rx are `Setup/MIDI/ProgramChange.Tx` and `.Rx`; channel 1 number 5 to scene 1.00 is `ProgramNumber[4].Param` "SCENE,A,1.00" (DM Editor 2.0 save).
- CUE A L is 0x05000000 and CUE B R 0x05000011 on output kind 0x050 (DM Editor 2.0 save, 2026-11-02). This settles the "output kind 0x050" line under "What we don't know".
- Word clock: Dante 48 kHz moves `WordClock.Source` from "DANTE96000" to "DANTE48000" alone; internal 48 kHz is "INT48000" with `DanteNetwork[0]/Config.EnableSyncToExternal` 1 (DM Editor 2.0 saves).
- Stereo Delay: SYNC is word 7, NOTE L and R words 8 and 9, BPM word 10, note codes 1-14 (1/32T to 2/1); DM Editor rounds the note time where PM Editor truncates it (editor saves).

## What we don't know

- A console load of a written file: not tested. Only the editor has loaded these files.
- DM7 firmware 1.x and every firmware other than V2.01: read only.
- DM7 Compact: read only. No write test ran on a DM7 Compact session.
- Icons, DCA assigns, and mix, matrix and DCA names: read only. Icons and names read as stored, unproven.
- Stored scenes: refused.
- A channel on another EQ type: the HPF element is not proven. `show` prints `-` and `hpf` refuses the channel.
- Sends, EQ, dynamics, delay, inserts and the output patch: not read.
- Mix, matrix and stereo faders, ON keys and bus types: not read.
- User key files (`.dm7u`), scene-only files and library files: refused by design.
- Version bytes of a `.dmxf`: a contributor reading (pull request #2) says `56 02 00 00`; this repo says `56 02 01 00` = V2.01 (FORMAT.md 4.1, BB-G2-WALK). Needs a save that settles it, for example the same session saved from DM Editor 2.0.0 and 2.0.1. The same reading gives `56 01 36 00` for one `.dm7f`, not compared with the V1.53 and V1.73 shows here.
- `#FILE` entry bytes 24 to 27 (name length + 8) and byte 43 (always 8): meaning not known.
- Whether a console, not DM Editor, accepts recompressed entries with unchanged save ids.
- Output kind 0x050, seen in pairs on ports 0 and 1. The mix and stereo insert send kinds 0x13E and 0x142 are unconfirmed (no save).
- The Dante patch "unit + 1" rule has no controlled save behind it.
- AES/EBU and USB inputs as a channel's own patch: seen only as insert returns. Kind 0x064 as an empty outboard slot: screen check only.
- FET Limiter word 6 (-545 to -455 seen; set to -540 when In-Out Link went on). Legacy Comp ratio words past 200; Comp 260 knee indices other than Soft-2; Diode Bridge ratio index 0.
- Key filter LPF and BPF spellings; the `SourceSelect` text for DYN2's Other Pre Proc.
- Delay scale codes 1 and 2 (unconfirmed reading: feet and samples); phones points (code 50 seen); meter points.
- Theater banks C and D and what `ActorSelect` does.
- The Mix Minus `BusType` spelling and every Broadcast Package field (greyed offline).
- Virtual Soundcheck: what `VirtualSC.Safe` and `SET/VirtualSC.MasterOn` do (unconfirmed reading: the channel's exemption and the master switch), and one show whose Playback In ports in the file did not match the editor page.
- Per-strip `CueButton.Assign` codes; whether CUE A and B mode are one setting or interlocked.
- A DM7C-labelled show that names channels past 72.
- Scene `Focus.DataFormat` targets, fade time unit, scene GPI codes, and what the two `SceneList` banks and the two `RecallSafe` copies are (unconfirmed reading: split sides).
- Where library presets other than input and output channel presets sit.
- FX rack parameter units for types not seen in shows; the reverb time index table. `FX.SlotSize` 0 on the second unit of a 2-unit type is unconfirmed.
- Six Premium Rack groups in a `.dmxf` matching 64 units plus the 32 a DM5 PY-DSP adds: unconfirmed.
- Rio D3 output gain, polarity and delay (`.dmxf` only, `SET/DanteRemoteControl/IOUnit/OutputPort[256]`): not seen on hardware.
- Portico 5033 word order: an earlier reading of DM7 files put word 0 as ALL BYPASS and each band switch before its band; the RIVAGE PM Editor reading in `references/premium-rack.md` puts word 0 as TRIM and each switch after its band. Both agree on the switch and gain words. Needs a controlled save.
- Rupert EQ810 words 6 and 7 (one reading: word 7 at 4 is the 185 Hz high pass, word 6 at 1 the 16 kHz low pass).
- DynamicEQ4 RATIO above 50 (a boost): assumed symmetric with the cut law, unconfirmed. DynamicEQ6 shelf Q law, and the A/R preset slots of bands 2 and 3.
- The +48V master on DM7 firmware 1.x: read by the path of the V2.01 test, not tested in DM7 Editor 1.7.5.

## Session notes

*Add a dated line here after every session: `YYYY-MM-DD, firmware, what you found.`*

- 2026-10-29, DM Editor 2.0, markcarlberg's controlled saves mapped patch codes, dynamics words, tap points and bus fields (`references/dm7-fields.md`).
- 2026-10-30, DM Editor 2.0 and RIVAGE PM Editor 7.2, DynamicEQ4 Q law corrected against a DM Editor reading (0.91 at 61); MBC4 words proven on both desks.
- 2026-10-31, DM Editor 2.0.1, DM7 V2.01: the +48V master flipped in the editor and read at `Unit.48VMaster`; a file with the master off loaded with System Setting showed the master off and the channel 48V lamp lit. Ported to `references/dm7-fields.md` and `references/FORMAT.md` (BB-DM-MASTER).
- 2026-11-05, DM7 Editor 1.7 (V1.73 layout), controlled saves placed Legacy Comp, Diode Bridge and FET Limiter words, output insert send kinds and FX rack word laws (`references/dm7-fields.md`).
- 2026-08-03, DM7 Editor V1.7.5, a session with channel 1 renamed loaded and showed the new name; offline, the +48V and phase buttons do not respond; the file-open sheet remembers the previous folder, so a scripted load can reload the old file (`references/editor-acceptance.md`).
- 2026-09-01, DM7 Editor (version not recorded), a real show with mix-bus names not written opened with the factory names Mix 1 to Mix 8.
- 2026-12-06, DM Editor 2.0, contributor notes: the Rack Allocation recall safe, what a recall moves, scene FOCUS cells and lamps, Dante device mounts and patch unit, PORT TO PORT, program change, word clock and Stereo Delay words, from one-change saves, recalls and loads.
