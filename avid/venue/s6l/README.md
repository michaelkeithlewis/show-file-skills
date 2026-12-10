# Avid VENUE S6L

Covers S6L shows from VENUE 5.0 and later. File extension: `.dsh`.

## Tooling

- [`scripts/s6l_tool.py`](../scripts/s6l_tool.py) reads with `info`, `strips`, `plugins`, `snapshots`, `check` and `json`.
- The same script writes with `edit`: names, faders, colours and rack slot clears. Run `info` first. The `edit:` line says if the show can change.
- Format notes: [`references/S6L-FORMAT.md`](../references/S6L-FORMAT.md). Every fact has an evidence label. Skill: [`SKILL.md`](../SKILL.md).
- Open every edited file in VENUE Standalone with **Filing** > **Load**. Save the file there. Load only that save on a console.

## What we know

- `edit` opens only on VENUE 8.2 shows from an E6L-192 engine with no snapshots.
- Each write passed Filing > Load in VENUE S6L Standalone 8.2.0.187. VENUE's save held every value, and no other node differed beyond three named nodes.
- Limits: 16-character names, faders from -inf or -144 to +12 dB, colours 0 to 8.
- Counts inside the gate: 192 inputs, 80 auxes, 16 groups, 24 matrixes, 3 mains and 48 VCAs. The mains need an L-R plus Mono show.
- A rack slot clear works on an input, group or matrix insert, or a slot that is not routed, with no sidechain key.
- Plug-in racks and AAX SDK default format settings are PROVEN reads. A Channel Strip slot matched the Avid System Guide screenshot.
- Rack and position are PROVEN for positions 1 to 7, and STRONG for positions 8 to 25.
- Parse and write give identical bytes on 23 of 23 private shows from VENUE 7.0 to 8.2. The file has no checksum.
- Engines: `Main Rack Type` 4 is E6L-144, 5 is E6L-192, and 7 is E6L-112. All three are STRONG.
- VENUE converts a 7.x show to 8.2 on load. The converted show then needs VENUE 8.2.

- A contributor's one-change saves in VENUE 8.2 Standalone (markcarlberg) read further fields: mute, safes, pan,
  polarity, delay, direct outs, VCA and mute group membership, filters, dynamics switches and key sources, the output
  patch, preamps and 48V, aux pre points, matrix levels and sources, and the bus split. The tools do not use them yet
  (`references/S6L-FORMAT.md` section 10).
- `Main Rack Type` 8 is E6LX-128, 9 E6LX-176 and 6 E6LX-256, and `Console Type` 5 to 10 is S6L-24, 24D, 32D, 16C,
  24C and 48D. PROVEN for reading by one Standalone save per engine and surface (section 10.10); the tools still
  refuse these engines.
- VENUE 8.0 and 8.1 snapshot streams convert to the 8.2 layout by fixed record rules that reproduce VENUE 8.2's
  resave byte for byte in ten of thirteen pairs (section 10.11).
- 48V on an S6L belongs to the input socket. Switching it on a channel moves nothing in any channel strip. Proven by a byte compare of a desk-written pair with and without 48V.
- No S6L strip has an uncoloured state. Every one of 15,714 input strips in 87 desk-written shows carries one of eight named colours. Proven by count.

### Contributor notes, proven 2026-11-01 to 2026-12-06

Each line was proven in VENUE S6L Standalone 8.2.0.187 unless it says otherwise.

- The input patch: `InputStrip` +88 (left) and +90 (right) are the patch VENUE uses, and +229 and +231 hold a copy. A written file with a stereo input's right code set loaded with both sides patched, and with it 0 the right side came up empty (load and Save As). This settles the line under "What we don't know" that says bytes 88 and 89 are a copy and VENUE restores its own patch, for 8.2.
- A stereo input's right-hand code is not always the left one plus 1: real shows hold 0, the left's own socket, and codes lower down (files; the load above proves VENUE takes them as written).
- An input's group-assign bytes (`InputStrip` +1 to +8) are a copy VENUE fills from the sends list on load and save: 1,250 of 1,250 matched after a load and Save As of a written file.
- A snapshot scope button gates exact stream records: FADER, MUTE, PAN, EQ, DYN, PRE, AUX/MON, H/W, DLY, NAME, MTX and BUS each moved its own set of the 186 records, and no record sat under two buttons (recalls with one button off at a time, compared with a recall with every button on).
- A snapshot's scope mask holds one bit per button: 0 PRE, 1 EQ, 2 DYN, 3 AUX/MON, 4 AUX/FX, 5 PLUG, 6 PAN, 7 FADER, 8 MUTE, 9 MIDI, 10 VCA, 11 NAME, 12 BUS, 13 IN, 14 OUT, 15 H/W, 16 MTX, 18 DLY, 21 MED, 24 LAYT, 25 AUX/USR (stores with one button off, each mask read back).
- Matrix sources are gated by MTX, a group's automix by BUS, input gain and HEAT by PRE, and plug-in data by PLUG (recalls).
- A new snapshot leaves the three mains out of its strip scope, and its mask holds FADER and MUTE plus one bit not yet named. A recall of such a snapshot moved only faders and mutes (new stores read back, then recalled).
- A recall moves only what its scope holds; strips out of scope keep every value (recalls with a narrowed scope).
- The recall safe grid keeps Fader and Mute on their own bits (7 and 8); bits 3, 14, 16, 18 and 21 are EQ Param, Pre H/W Ins, HPF, Gate In and Comp Param (one cell ticked a save, on seven inputs). VENUE honours recall safes on every recall, whatever the snapshot's scope (recall with every button and strip on).
- No snapshot holds the talkback route, mute group membership, the Monitor A type, layout recall, the channel safe or the strip colour (single-change stores compared record by record).
- A store takes a new counter and stamp; a recall leaves the stored pair alone and sets `Last Recalled Snapshot` to the snapshot's number negated; a load lifts the counter above every stored snapshot's (stores, recalls, saves and loads compared).
- VENUE writes `Current State` from the show's own strips on save, and a load and save changes a stored snapshot's mono width byte from 0 to 100 (load and Save As of three written files).
- On load VENUE raises an input's LO band Q below 0.50 to 0.50 and keeps HI and mid band Qs below it, and caps a matrix slot level at 0.0 dB while strip sends run to +12 dB (load and Save As: three of three Qs raised, five of five slots capped).
- Matrix source codes depend on a show-wide option (`Misc Options` +0): with it 0, an input's code 02 is Post-Fader; with it 1, 02 is Pre-Fader Post-Mute and 06 is Post-Fader (load and Save As of a written file, and one slot changed on the page).
- A Stage 16 on Stage 3 puts Analog n at output place 285 + n and AES 2 at place 207 (one-change save of two patches; a matrix written at 288 showed on Analog 3).
- A Monitor A delay written as a 48 kHz sample count is saved back as the 96 kHz count halved, rounded down (load and Save As: 15 came back 14).
- Console options: the oscillator level is tenths of a dB with the signal 0 to 5 and the frequency in Hz; the 2-Track level is tenths of a dB (-18.0, -7.0 and +4.0 saved); tap tempo is a u32 in thousandths of a BPM (20 and 500 saved at the knob ends); snapshot crossfade time is in tenths of a second (one-change saves).
- VENUE switches the oscillator IN off on load (load of a written file), and keeps 31 characters of a show name (a 51-character name pasted in).
- A graphic EQ unit is a 31-band record with its own IN and OUTPUT, given to a strip as its GEQ is switched on; a linked main L and R share bands (three one-change saves).
- A pre-fader hardware insert holds its IN, send port and return port on the strip; plug-in bypass moves no strip or rack field (one-change saves).
- A group's automix IN and gain (0 to +18.0 dB) sit on the group's own record, and a bus's polarity sits where an input's does (one-change saves).
- Events: VENUE 8.2 saves three event lists; combine OR or AND, a Wait in tenths of a second, the Active state and DISABLE ALL each moved one field (two saves of a show with events added).
- A VENUE 7.x show comes in two layouts (7.0 and 7.2). Opened and saved untouched in 8.2, every strip blob grows, the third event list and `Current State` are built, a 32-slot matrix mixer keeps its sources in two places, and a Comp/Lim attack above 100 ms is kept (a 7.0 and a 7.2 show opened and saved).
- A 7.x file's I/O card bytes are not trusted by 8.2: its Dante inputs came back as analog in 8.2's resave (a 7.0 and a 7.2 file opened and saved).
- A Dante card slot gives its inputs a digital trim in tenths of a dB, not the analog head amp; a recall of one trim change moved exactly one trim entry (recall and save).

## What we don't know

- A console load of a written file: not tested. Only VENUE Standalone has loaded these files.
- VENUE 7.0 and 7.2 shows: read-only. No VENUE 7.x Standalone has loaded a written file.
- E6LX engines and which `Console Type` value is which surface: UNVERIFIED.
- Other engines on 8.2, FX returns, PQ strips and L-C-R mains: refused.
- Snapshots: the record is not decoded, so a show with snapshots is read-only.
- The patch: VENUE puts its own patch back, so the tools never write it.
- Preamps, 48 V, the patch source, the output patch, mutes and VCA members: not read.
- HPF, EQ, dynamics and sends: STRONG reads, not load-tested as writes.
- Plug-in settings in other formats: shown as "settings stored" and never changed.
- Slots past rack position 25: the map is not proven.
- The input patch code: a contributor reading says `InputStrip` byte 88 is a u16 block-coded patch code; repo says
  bytes 88 and 89 are a copy and VENUE restores its own patch; needs a save that settles it (section 10.12).
- FX return strips: the contributor's 8.x shows hold none (returns are inputs fed by a rack); section 3 lists the
  array as STRONG. Unsettled.
- Bus HI and LO type bytes, bus makeup, Local input record stride, Stage 4 to 6 outputs, and what each snapshot
  recalls (section 10).

## Session notes

*Add a dated line here after every session: `YYYY-MM-DD, firmware, what you found.`*

- 2026-10-29, VENUE 8.0.3.1, 8.1.0.216 and 8.2.0.187 Standalone, contributor notes (markcarlberg): strip, bus, matrix, output patch and preamp fields from one-change saves; engine and surface codes; snapshot record framing and the 8.0 to 8.2 rules.
- 2026-10-30, VENUE 8.1.0.216 and 8.2.0.187 Standalone, contributor notes (markcarlberg): 8.1 to 8.2 snapshot rules; snapshot record 235 is built from record 46, not a constant.
- 2026-10-18, VENUE Standalone (version not recorded), a generated S6L show was accepted in a recorded editor run. On an S6L, 48V belongs to the input socket, not the channel (`references/editor-acceptance.md`).
- 2026-08-14, S6L desk-written shows (86 swept), a no-edit round trip is byte-identical, and a stereo link was found in exactly two of the 86.
- 2026-12-06, VENUE S6L Standalone 8.2.0.187, contributor notes: snapshot scope buttons and mask bits, recall safes, what a recall moves, what VENUE changes on load and save of a written show, the input patch at +88/+90, console options, events and 7.x shows, from one-change saves, recalls and loads ("Contributor notes" above).
