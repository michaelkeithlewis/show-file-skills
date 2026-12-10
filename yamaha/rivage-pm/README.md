# Yamaha RIVAGE PM

Covers PM3, PM5, PM7 and PM10. File extension: `.RIVAGEPM`.

## Tooling

- No command works on these files. [`scripts/yamaha_tool.py`](../scripts/yamaha_tool.py) refuses a RIVAGE PM file with one sentence.
- Format notes: [`references/FORMAT.md`](../references/FORMAT.md), sections 4 and 6.
- RIVAGE PM sections: FORMAT.md 4.7 to 4.10. The RIVAGE PM tests: FORMAT.md 1.4.
- The facts below come from black-box tests on real PM5 shows at V7.20. No reader or writer for this model line is in the script yet.
- Contributed field maps (not used by the script): [`references/rivage-fields.md`](../references/rivage-fields.md) and [`references/premium-rack.md`](../references/premium-rack.md).

## What we know

- RIVAGE PM files use the generation 2 container, `#YAMAHA MBDF`.
- A new session saved by RIVAGE PM Editor 7.2.0 walks to its exact end and rebuilds byte for byte (BB-G2-WALK).
- The header model text is `Rivage`. The session carries the editor's version, V7.20 (BB-G2-WALK).
- RIVAGE PM's compressed fields are a body with no schema of their own ([`references/script-notes.md`](../references/script-notes.md)).
- Two real PM5 shows saved on a console at V7.20 (CS-R5 surface, DSP-RX-EX engine) walk and rebuild byte for byte: the outer file, and every inner file in every `#FILE` entry (BB-RV-WALK).
- The compressed `#MMS FIELD` and `#MMS FILTER` bodies are zlib streams. Each one inflates to a complete `MMSXLIT` section with its own schema, which differs from the line above. Every schema MD5 matches and every size adds up, 4,926 sections per show (BB-RV-WALK). See FORMAT.md 4.7.
- The layout rule of FORMAT.md 4.3 gives the exact stored element size of every collection in both shows, about 119,600 collections each (BB-RV-WALK).
- The live state is in `Current/CurrentParam_1` and `CurrentParam_2`. Engine `EN00` holds the show. In both shows, engine `EN01` holds factory defaults (BB-RV-WALK).
- `CurrentParam_1` and `_2` can differ in a console save: one show had them identical, the other had the Stereo A and B fader levels different and nothing else (BB-RV-COPIES). A write must go to both.
- PM Editor 7.2.0 loads a file with a channel ON and a channel name written into `EN00` of both copies and recompressed with zlib level 1, and its re-save keeps the write (BB-RV-LOAD).
- Stored scenes keep their own values. A write to the current state does not change a stored scene. A write into a stored scene holds through a recall in PM Editor (BB-RV-SCENE).
- Scene number, scene title, focus and fade flags, channel names and ON keys, and channel EQ and plug-in library recalls written into a show all loaded in PM Editor, and its re-save kept every write (BB-RV-BUILD).
- User Defined Key labels live in the setup section (BB-RV-UDK). A write of them is not load-tested.
- Genius.lab macros are a single-byte XOR over JSON (BB-RV-MACRO). See FORMAT.md 4.10.
- Levels are signed 16-bit in 0.01 dB, -32768 = -inf, as on DM7 (BB-RV-LOAD).
- PM Editor's selective scene load leaves the scenes that are not in the load in place (BB-RV-SELLOAD).
- RIVAGE PM Editor 7.2 controlled saves (markcarlberg, pull request #2) placed: the tap point codes (30 to 120, no 200 or 210); `HPF[2]` and `LPF[2]` as the A/B banks that follow `PEQ.Select`; `TheatreSelect` as Theatre mode's A to D choice; dynamics `TypeNo` 6 FET LIMITER and 7 DIODE BRIDGE with their settings in `Parameter[k]`; the insert send code; Premium Rack slot codes; MONITOR and CUE output codes; cue `Out.Mode`; `CueButton` assigns; custom fader `Course[0]` = bay R; cue and monitor master `ChID` kinds; `VirtualSC.Safe` and `MasterOn`; TWINLANe `Permission` and `On` set by PULL then APPLY (`references/rivage-fields.md`).
- Two editor blanks that differ only in engine differ only in `Status_2` `EN00/pp` and the save id (controlled save).
- A DSP-RX file can carry Premium Rack mounts in racks 25 to 32, left by a DSP-RX-EX session (save).
- With PM7 remembered, RIVAGE PM Editor still uses the last DSP picked, so a PM7 file can carry another engine's counts; a new offline session restores the previous session's state (editor test).
- PM Editor V7.10 controlled saves on a PM3 project (CS-R3, DSP-RX) placed: the `#END` record as required (without it the editor refuses the file as `TYPE ???`); the 16-character file name limit; dynamics `TypeNo` 5 DUCKING and the COMP260, gate and ducking units; the three changes that pair two mixes, byte for byte against the editor; CS1 OMNI, DSP HY slot 2 and M1 RY slot input codes; the surface output patch paths; the PM Editor CSV set, which round-trips to the same bytes (`references/rivage-fields.md`, sections V7.10).
- REV-X REV TIME, INI. DLY and filter words; SP2016, Y7, SPX Reverb and SPX Stereo Delay words; MBC4, DynamicEQ4 and DynamicEQ6 words were pinned by controlled saves (`references/premium-rack.md`).
- PM Editor V7.2.0 controlled saves placed the top of the dynamics ranges: COMP260 ratio 300:1 then inf, PM Comp and EXPANDER ratio 20:1 then inf, DUCKING range -72 dB then -inf, GATE range -inf (`references/rivage-fields.md`, section V7.20).
- On a stereo main, a matrix send level belongs on the L leg only. A level on the R leg makes PM Editor V7.1.0 show every matrix send on that main at -inf (editor load, `references/rivage-fields.md`).
- `BusType` FIXED, the matrix `Delay.Time` in microseconds and a matrix pan knob that writes nothing were placed by controlled saves in PM Editor 7.1.0 (`references/rivage-fields.md`).
- RIVAGE PM Editor loads a generated file and the surface shows the generated names, IN1 to IN144. Proven by two discriminating loads against a renamed control (2026-08-23).

### Contributor notes, proven 2026-11-01 to 2026-12-06

- With the Rack Allocation recall safe on (`EN00/stup/RackAllocation/RecallSafe.On`), a recall leaves an input's insert return and the output that plays its insert send alone; with it off the current mix matched the scene with 0 differences (PM Editor V7.20, recall, Save All, compared, 2026-12-06).
- A recall lands head amps, output patch, effects and pairing: the current mix matched the stored scene with 0 differences, against 2,121 before the recall (PM Editor V7.20, two recalls, Save All, 2026-12-06).
- Scene FOCUS cells are bits of `EN00/sinf/Focus`: an input's EQ cell sets `EQ`, `EQParam`, `EQTheatreSelect` and `Filters`; FADER sets `Fader` alone; ALL sets `All` and every cell (PM Editor 7.2 saves).
- A scene's `#MMS FILTER` sections are all 00 with FOCUS off and all FF with FOCUS on, whatever cells are lit (PM Editor 7.2 saves). This settles the FILTER-mask line under "What we don't know".
- RECALL SAFE columns, one lit per strip with SAFE on and ALL off: PATCH sets `ChannelPatch`; HA sets the head amp's gain, SILK, phase and MS decode; D.GAIN PHASE sets `Phase` and `ChannelGain`; DYN 1 sets `Dynamics[0]`, `DynamicsParam[0]` and `DynamicsTheatreSelect[0]`; DELAY `Delay`; INS 1 `Insert[0]`; PAN `PanRouting`; TO ST `PanRoutingToStereo`; CH ON and FADER their own cells (PM Editor 7.2 saves, 2026-11-23).
- A MIX row with SAFE on lights `BusType` with every column, so no column owns it (PM Editor 7.2 saves).
- Input insert point codes: PRE FILTER 30, PRE EQ 50, PRE DYN1 60, PRE DYN2 70, PRE FADER 100, POST ON 120; 110 shows as PRE FILTER (PM Editor 7.2 saves).
- `EN00/stup/WordClock.Source` takes "INT44100", "INT48000", "INT88200" and "INT96000" (PM Editor 7.2 saves).
- An MY card input is word `0x028` with sub-code 8 x (slot - 1); its output is `EN00/proc/MY[s]/OutputPort[p]` (PM Editor 7.2 saves and a load).
- `stup/CustomFader[0].Mode` 0 is USER SETUP MODE and 1 SCENE MODE (PM Editor 7.2 save and load).
- THEATRE unit mode keeps banks A-D in `EN00/stup/InputChannel[n]/PEQ/Bank[0..3]` (PM Editor 7.2 save).
- An output port's delay is `Delay.On` and `Delay.Time` in microseconds: 250 ms is 250000 (PM Editor 7.2 save). This settles the output port `Delay.Time` units line under "What we don't know".
- A Premium Rack unit on a strip's Insert 2 loads and shows on Insert 2 A while Insert 1 holds a graphic EQ or a loop (PM Editor 7.2 load).
- An input patched onto an RY16-DA loads unpatched with no head amp (PM Editor 7.2 save).

## What we don't know

- Every value in the file: refused until a reader for its sections exists.
- Channels, patch, processing and scenes: nothing on this model line is decoded.
- Real RIVAGE PM shows: the docs name only a new editor session.
- Which of `CurrentParam_1` and `_2` a console load uses when they differ.
- What `EN01` holds on a system that runs two engines.
- Whether a scene's FILTER sections are the focus mask, the fade mask or both. Both flags changed in the same test.
- The `RIO` and `CSIO` `proc` sections in the current state: not read. They may hold stage box head amps.
- Scene sections `BAP`, `CAP` to `CXP`, `HAP` and `HBP`: not mapped.
- Sends, dynamics, output patch, and mix and matrix bus settings: not mapped.
- A written file loaded on a console: not tested. Only PM Editor has loaded these files.
- Firmware other than V7.10 and V7.20, and PM7 and PM10 files.
- Scene sections `BAP`, `CAP` to `CXP`, `HAP`, `HBP`: a contributor reading (pull request #2) maps `BAP` to engine I/O, `CAP` to `CLP` to `RIO000` to `RIO011`, `CMP` to `CXP` to `RIO100` to `RIO111`, and `HAP` and `HBP` to the surface units, by schema. Not tested by a recall.
- Genius.lab macro keys: a contributor reading names an `Automation` root and step keys `Category`, `FunctionCategory`, `FunctionElements`, `Parameters`, `Value`; FORMAT.md 4.10 names `Macro` items with `Trigger`, `Condition` and `Action` atoms carrying `Logic`, `Comparison`, `Assignment`. The two readings are not compared on one file.
- `CurrentParam_1` in an editor-made DSP-R10 file: a contributor reading says it is a full-size factory state the editor never brings into step, and suggests reading `_2`. Which copy a console uses is still open, so a write still goes to both.
- I/O rack input patch codes for racks other than M1 (the V7.10 saves proved M1 RY slots only, `402 01`, index 32 + (slot - 1) x 16 + port). The second TWINLANe network's sub-code.
- I/O rack UnitIDs 0x201 and 0x202 for M1 and M2 in `Status_2`: unconfirmed.
- Output port `Delay.Time` units (unconfirmed reading: µs). Which strip point the `03C 28` recording feed leaves from.
- Where the +48V master lives: `Unit.48VMaster` is 0 in every file, condenser shows included.
- Whether LEGACY COMP (V7.2 DYN2 menu) is the V7.10 editor's PM Comp, `TypeNo` 0; whether DYN1 offers FET or Diode; the order of a Diode Bridge's recovery and gain words.
- Where Theatre banks C and D keep their contents, and where UNIT MODE is stored.
- What a mirrored engine looks like (no editor save can make one).
- Where Dugan channels 3 to 32 are back-patched; monitor sources `058 00` and `050 00`; oscillator sine mode words (no file holds one).
- Whether DSP-R10 and PM7 schemas run 24 or 32 racks; whether the editor recomputes the resource meter on load.
- The PM7 counts: one console save says 144 / 60 / 36, one PM7 editor blank says 144 / 72 / 36 (that blank was made with a remembered DSP-R10 choice).
- The `.PM10ALL` engine (144 inputs suggests DSP-R10); local I/O counts per surface model.

## Session notes

*Add a dated line here after every session: `YYYY-MM-DD, firmware, what you found.`*

- 2026-10-29, V7.20, a channel ON and name written into the current state of a real PM5 show loaded in PM Editor 7.2.0; the re-save kept the write.
- 2026-10-29, V7.20, a write into a stored scene held through a recall in PM Editor.
- 2026-10-29, V7.20, scene renumber and rename, focus and fade off, names, channel EQ and plug-in library recalls and channel ON in one file loaded in PM Editor; the re-save kept every write and left every scene file byte for byte.
- 2026-10-30, V7.20, two real PM5 shows walk and rebuild byte for byte; every compressed section is a full MMSXLIT section with a matching schema MD5.
- 2026-10-30, V7.20, `CurrentParam_1` and `_2` differ in one console save (Stereo fader levels).
- 2026-10-29, V7.20, markcarlberg's controlled saves in RIVAGE PM Editor 7.2 mapped tap points, A/B and Theatre banks, dynamics type numbers, insert and rack codes (`references/rivage-fields.md`).
- 2026-10-30, V7.20, markcarlberg's controlled saves pinned DynamicEQ6, SP2016, Y7, SPX and MBC4 words (`references/premium-rack.md`).
- 2026-10-30, V7.10, PM3 (CS-R3, DSP-RX) controlled saves in PM Editor: dynamics units and `TypeNo` 5, mix pairing, input and surface output patch codes, the CSV set (`references/rivage-fields.md`).
- 2026-11-03, V7.20, controlled saves in PM Editor 7.2.0 placed the COMP260, PM Comp, EXPANDER, GATE and DUCKING range ends (`references/rivage-fields.md`).
- 2026-09-07, V7.10, controlled saves and editor loads in PM Editor 7.1.0 settled where a stereo main keeps its matrix send levels (`references/rivage-fields.md`).
- 2026-09-06, V7.10, controlled saves in PM Editor 7.1.0 placed `BusType` FIXED and the matrix delay; a matrix pan knob wrote nothing (`references/rivage-fields.md`).
- 2026-08-23, RIVAGE PM Editor (version not recorded), a file with channel 1 renamed KICK flipped the surface to KICK on factory defaults, then a generated file flipped it to IN1 to IN144 (`references/editor-acceptance.md`).
- 2026-10-17, RIVAGE PM Editor (version not recorded), channel capacity follows the DSP: 144 on DSP-R10 and CSD-R7, 120 on DSP-RX, 288 on DSP-RX-EX; PM3, PM5 and PM10 export as DSP-R10 and PM7 as CSD-R7.
- 2026-12-06, PM Editor V7.20, contributor notes: the Rack Allocation recall safe, what a recall moves, scene FOCUS and FILTER, RECALL SAFE cells, insert points, word clock, MY cards, output port delay units, from one-change saves, recalls and loads.
