# DiGiCo engine findings

This page holds facts that the web engine at [I Don't Own a PC](https://idontownapc.com) proved and that the code in this folder does not use yet. A fact about one model line is in [`quantum/README.md`](../quantum/README.md) or [`sd/README.md`](../sd/README.md). Each fact says how it was proven.

The last section lists the guards that the scripts in this folder still lack. A note does not stop a bad file, so read that section before you trust a build.

## Input paths and bus slots

Measured in the real offline editors, Files > Session Structure, at every build the engine writes (V1455 to V2242), on 2026-10-24. No limit changes with the firmware. The numbers per console are in the model READMEs.

- The dialog counts input paths, not channels. A mono input takes 1 path and a stereo input takes 2. Proven on SD7, Quantum 5 and SD12 at V2242: one added stereo input took 2 from the spare count.
- An FX return is an input channel, so it counts the same way. A stereo return takes 2 paths.
- Bus slots are the aux and group widths added together: mono 1, stereo 2, LCR 3, LCRS 4, 5.1 6. The stereo Master counts. The 4 solo paths do not count.
- The dialog allows (widest group width - 2) more bus slots when a group is wider than stereo.
- Three limit rules exist. `fixed`: paths and bus slots have separate limits, and matrix outputs do not count. `q5_pool` and `sd_pool`: paths share a pool (see the model READMEs).
- 96 kHz does not change a limit, except the bus limit on SD5 and SD7. This replaces the comment in `buses.py` that says 96 kHz budgets are not measured.

### A file over the path limit

A file with too many paths loads and re-saves unchanged, because the load check reads channels, not paths. The damage comes later:

1. The Session Structure dialog opens the file clamped to the limit.
2. The first Restructure deletes the last mono inputs, as many as the paths are over. The count box skips stereo inputs.

Proven on Quantum 225: a file with 64 inputs, 12 of them stereo (76 paths), opened at 60, and a Restructure with no change deleted inputs 61 to 64. The Quantum 112 V2242 offline program opens a file with 80 inputs, 2 of them stereo (82 paths), at 78 inputs and 0 spare processing, not -2, with inputs 79 and 80 still on the surface. Restructure was not run on it.

A real console processes the paths past the limit. Proven on a real Quantum 112 at V2242, without Pulse: the same 82-path file, written by bytes with every input patched to the console's oscillator, loaded with no message, and every input meter showed signal, both sides of the two stereo inputs included. Inputs 1 and 2, made mono on the console, could not be made stereo again: the surface keeps to the limit. Why the engine runs past the limit, and how far, is not known.

## Header console check

Every editor and console runs a console check on the file header. A file that fails loads as the empty default session, with no dialog and no error. Your show is gone from the screen, and a save writes the empty session.

The check reads these header fields. The limits per console and build come from the check routine of each offline editor. The model matched the routine with 0 disagreements on 3,000 fuzzed headers and 162 real headers per build and option state.

| Header | Field | Rule |
| --- | --- | --- |
| `0x26` | input channels | at most the console's input count |
| `0x93` | matrix outputs | at most the console's count |
| `0x94` | control groups | at most the console's count |
| `0x96` | matrix inputs | at most the console's count |
| `0x97` | graphic EQs | at most the console's count |
| `0x36`, `0x46` | aux and group counts per width | sum of width x count, at most the bus limit + (widest group width - 2) |
| all of the above | SD5 and SD7 only | 1 + inputs + matrix outputs + bus paths, at most 256 |

- This limit is not the dialog limit. The Quantum 5 check allows 256 inputs and 134 bus paths and does not know the dialog's pool, so a file can pass this check and still be cut by the dialog.
- The check reads channels. A file with too many channels fails here, and it does not reach the Restructure case above.
- The counts are not the whole check. A plain SD12 editor also refused an SD12-96 file that was inside the plain counts ([`sd/README.md`](../sd/README.md)).

## Header byte 0x25, bit 0x10

The bit means "this console's extension", and its meaning depends on the console:

| Console | Bit means |
| --- | --- |
| SD12 | SD12-96 |
| SD11 | SD11i |
| Quantum 225, Quantum 338 | Pulse |
| SD5, SD5 CS, SD7, SD8, SD9, SD10 | nothing to act on: every default session sets it |

Proven by the header of 121 editor-saved default sessions. Quantum 112, 5, 7 and 852 defaults, and plain Quantum 225, Quantum 338, SD11 and SD12 defaults, have the bit clear.

The extension belongs to the editor, not to the file. The rule for each direction is in [`sd/README.md`](../sd/README.md).

## Inserts: rules for every console

- An input channel's inserts live in module 08. Band 0 is insert A and band 1 is insert B. The slots are `02` on, `fe` send route, `00` return route, and `e1` insert point on Quantum.
- The destination holds the channel as its source, as a tap. Quantum writes `08 <band << 4 | side> <idx> 01`. The SD tap bytes are in [`sd/README.md`](../sd/README.md).
- A stereo channel takes two Spice Rack slots, two graphic EQs, both sides of an FX unit, or two sockets in a row. The channel names only the left one.
- Taking a destination from another channel clears that insert's send, return and on. The editor asks first ("Unroute these and proceed?"). Do the same.
- A destination that an aux, a bus or a direct out feeds is not free. The editor would unroute the feed.
- Clear the inserts before you remove a channel, and clear them on the right channel when two channels become a stereo pair. Clearing gives the destinations back. A tap left behind names a channel that is not on the surface, and the engine's routing check treats that as a fault.
- When a channel changes width, clear its routed inserts first and route them again for the new width. A split's right channel starts with no inserts.
- A snapshot holds its own insert routes and on switches. Store the snapshots again after you route inserts. What a console does when a recalled route names a destination another channel now holds is unverified.

The write op passed editor proofs: every planned slot was byte-exact in the editor's re-save on all 13 V2242 editors, on Quantum 225 V1619, and on a real 32-snapshot Quantum 225 V1619 show.

## FX units

- A TenTap delay takes 4 EngineChannels. Every other unit tested takes 2. This replaces "2 per unit" in the `fx.py` header. Proven on Quantum 225 V2242 and V1619 and SD12 V2242: the unit after a TenTap delay came back at its EngineChannel + 4.
- The editors re-pack the EngineChannels of every FX unit on load. Each pool (reverbs, other effects) fills from its start, in object id order. A hole that a removed unit left is filled. Units follow their object ids, not their rack numbers.
- Write the re-packed numbers on every add and every remove, so the editor's re-save stays identical. Every unit, preset, feed and return was kept in the 12 proof boots.

## I/O devices

The name switch of older editors has no case for some device types. A file for that build must not declare one.

| Device type byte | Device | Editors with no name for it |
| --- | --- | --- |
| `0x0d` | A20-Opto | V1619 and older |
| `0x0e` | Fourier Interface | V1619 and older |
| `0x0f` | Local Dante | V2025 and older |
| `0x39` | DMI AVB | V1455 |

Proven by reading the device-name switch in the Quantum 2 editor binary at each build.

## Fader banks

Tried in the real offline editors on 2026-10-31, at V2242 and, for the Quantum 225 and SD12, at V1619. The bytes are in [`FORMAT.md`](FORMAT.md), "Fader bank placement". The bay map of each console is in the model READMEs.

A bank move takes one bank to another button, layer or bay, or swaps two banks. The site engine follows these rules:

- Write the two u16 in section 212 and the same two in the 211 tail. Change nothing else. This is what the editor's own move writes.
- Allow a move only on a console family whose moves were proven in its editor: `Q2`, `Q3`, `SD5` and `SDC`.
- Refuse a move that would leave layer 1 of a bay with no bank. The editor adds a blank bank there on load. A swap never does this.
- After a move, check the layer the bank left. If its shown button is now empty, point it at a bank that is still in the layer: the button the bank moved to when it stayed in the layer, else the first one. The same move back then restores every byte.
- Refuse when the two copies of section 212 differ.
- Refuse while any snapshot has the Layout switch on in its misc scope, or when the snapshot list cannot be read. The first is a precaution (see "Layout and snapshots").
- A bank on no button can be put on a button. Write the same bytes as a move. The bank that was on the button goes to the bank list.

Proven on the Quantum 225 and SD12 (V2242 and V1619) and on the Quantum 326/338 and SD5 (V2242). The moves tried were inside a layer, across layers, across bays and from the Centre bay. In each editor the Fader Banks screen showed every moved bank. The boot re-save kept section 212 byte for byte and added no bank. A first proof file without the shown-button rule got a blank bank on each layer 1 that a move had emptied. Putting a bank from the list on a button was proven on an SD12.

Not tested: a bank placed on a position the screen does not show, and any family not named above.

### Layout and snapshots

Each snapshot keeps its own copy of section 212 ([`snapshots.md`](snapshots.md), options +0x012). With the misc switch Layout on, a recall puts back which bank each layer shows. A move can change the shown button of a layer, so the site engine refuses while a snapshot has Layout on. [`scope-and-recall.md`](scope-and-recall.md) reports that a recall leaves moved bank buttons where they were, so the refusal may be stricter than needed. No recall was fired on a file after a bank move.

## Fader banks on a console swap

A console swap writes a session for another console and keeps the settings of the old one (for example Quantum 326/338 to SD12). The site engine now carries the fader banks too: names, second lines, colours, strips and where each bank sits. It does so only for a target whose bank moves were proven (`Q2`, `Q3`, `SD5`, `SDC`). Any other target keeps its default layout, and the report says it was reset. Rules:

- Same family: keep every bank, record, layer and button as the source has them, and the button each layer shows.
- Another family: go bay by bay in order (the source's first bay to the target's first bay) and layer by layer. Keep a bank on the same button when the target has that button.
- A bank that does not fit goes to the first free button of the same layer number in reading order, then to the first free button anywhere. With no free button left it stays in the bank list on no button.
- Strips: an input keeps its internal index. An aux, group or matrix strip is matched by the number on the console, because the stored index is the bus's band byte. A strip whose channel the target lacks is emptied. A bank left with no strip at all does not come over.
- For what only the target has (later matrix outputs and control groups), add the target's own default banks with only those strips, on no button.
- A bay whose layer 1 ends with no bank gets a blank bank on its shown button, as the editor does on load.
- Strip view: on an SD target, write 0 (the SD view) in all 12 view bytes of every bank (+0x15d). Quantum banks hold 2 (the Mustard view) on Mustard strips, and the SD10 program breaks a strip whose slot holds 2: a black EQ graph and an access violation when its EQ opens ([`sd/README.md`](../sd/README.md), "Fader banks"). No SD file read holds a 2.
- Colours: the default colour of each kind of bank becomes the target's default ([`FORMAT.md`](FORMAT.md), set A or set B). The target's set is the one its own default session holds. The Quantum 5 and Quantum 7 defaults hold set B. On an SD target, any other colour becomes the nearest of the seven seen on SD banks.

Proven in the V2242 editors on five swaps: Quantum 326/338 to SD5, Quantum 326/338 to SD12, SD12 (V1619) to Quantum 225, Quantum 225 to Quantum 326/338, and a Quantum 326/338 with a bank on all 36 buttons to SD12 (34 banks, 10 on no button). In each editor the Fader Banks screen showed every bank on its bay, layer and button with its name, second line and colour. The boot re-save kept the bank list and section 212 byte for byte.

Not tested:

- A swap inside one family. The rule keeps the banks, section 212 and its tail copy as the source has them. This was byte-checked on default sessions of each family. No such file was booted in an editor. The model READMEs list the pairs.
- Strips. The runs compared bank names, second lines, colours and positions after the re-save, not the strips. The strip match comes from the site engine's own reading of the section 201 ids.

## Clearing snapshots

The site engine can remove every snapshot, snapshot group and setlist from a session. The bytes are in [`snapshots.md`](snapshots.md), "Clear all snapshots". Its rules:

- Run only on a console and build whose own editor did the clear and whose save matched: Quantum 225 at V1619, V2025 and V2242, SD9 at V2242, SD12 at V1619. Refuse any other pair, and name these.
- Judge the console by what the file was made for. An SD12-96 file and a Pulse file carry their own bit (header 0x25, bit 0x10), so they are not the plain console. Neither is load-proven.
- Refuse a session with no snapshots. Refuse one whose snapshot list or channel list cannot be read.
- Refuse a session with a section type whose default Global Scope is not known (type `12` so far).
- Change sections 210 and 115 and the Global Scope words of section 201, and nothing else. The live settings stay.
- After the clear, snapshots stop blocking the edits that refuse while a session has them: adding, removing, moving and pairing channels, a console swap, and a bank move when a snapshot recalls Layout. Other limits still apply to those edits.

## Editing one snapshot

The site engine changes one snapshot of a session: its settings, a delete, and a store (the editor's Insert New). The bytes and the proofs are in [`snapshots.md`](snapshots.md): "Settings of one snapshot", "Delete a snapshot, as the editor does it" and "Insert New, as the editor does it". Its rules:

- Run an operation only on a console and build where the editor loaded a file written this way and kept it, and where a delete and a store equalled the editor's own: Quantum 225 at V2242, SD12 at V1619 and SD12 at V2242. Refuse any other pair, and name these.
- Judge the console by what the file was made for. An SD12-96 file and a Pulse file carry their own bit (header 0x25, bit 0x10), so they are not the plain console.
- Refuse a session with no snapshots. Refuse one whose snapshot list cannot be read, or whose u32 after the pool is not 0.
- Refuse a delete, a store and a renumber on a session with setlists. The positions move with them, and no editor run covered it.
- Refuse a delete of the only snapshot. Clear all snapshots is the path that was compared ("Clearing snapshots").
- Refuse a store when the current snapshot's states carry scope flags or crossfade times (the five bytes from +0x34 of a state). Refuse a store where the number gap was never captured: any gap but 1.00 and 0.50, and a last number that is not whole.
- Refuse a renumber that leaves the number order. A snapshot takes a number between its neighbours.
- Refuse a recall time when header 0x5f is not 1, 2 or 5, and a time with hours over 23, minutes or seconds over 59, or frames at or above the frame rate.
- Cap a name at 31 characters and a note at 2000, in printable latin-1 (32 to 126 and 160 to 255), with line breaks in notes only. The caps are the site engine's own. The longest name in 47 real shows is 29 characters, and the longest note is 237.

Not tested: the same operations on any other console and build, on Pulse and SD12-96 files, and on a session with setlists. Update Current and a MIDI program change were not part of these runs.

## Restructure with snapshots

The site engine adds, removes and moves strips on a session that has snapshots. The site engine rebuilds section 210 by the rules in [`snapshots.md`](snapshots.md), "Restructure with snapshots". A change that is not proven stays closed: clear the snapshots first ("Clearing snapshots") or make the change on the console. Its rules:

- Run a change kind only on a console and build where the editor's own Restructure on a session with snapshots was captured and the rebuilt file equalled it:
  - Quantum 225 at V2242: add inputs (mono and stereo), remove inputs, move inputs, add and remove mono auxes, add stereo auxes, add and remove mono groups, add stereo groups.
  - SD12 at V2242 and at V1619: the same kinds, except move inputs.
- Refuse every other kind, console and build with one sentence that names the proven pairs. The refused kinds include: make a channel stereo, pair or split channels, remove stereo inputs, remove stereo auxes, remove stereo groups, move inputs on the SD12, and FX units with a return channel. The editor makes a channel stereo by removing it and adding a stereo one, and both of those run. The Quantum 112 offline program at V2242 also changes an input's width in place with Channel Setup and leaves the snapshots as they are ([`session-structure.md`](session-structure.md), "Restructure rules").
- Refuse an added aux or group on a session whose aux or group order is custom (mono and stereo mixed). Where the editor puts the new bus is not captured. A real Quantum 225 show saved at V1619 (3 snapshots, custom banks and aux order) gave a different result: the editor put a new mono aux second, where the site engine puts it after the last mono aux, and rebuilt the banks and sections 201, 211, 212 and 246 differently. The Quantum 225 at V1619 stays closed until a plain session with snapshots is captured there.
- Refuse a session whose snapshots keep a channel pool or their own modules per strip, whose pool states lack send or assign runs that the live strips hold, or that holds no copy of a strip kind to learn the stored params from.
- Rebuild section 210 once per Restructure, not once per step.

Not tested: the refused kinds above, Pulse and SD12-96 files, and every console and build not named.

## New buses start from the default strip

A new aux or group is not a copy of another bus. The editor writes the default strip of the console for that kind and width, and the default values in the new band of every strip that has aux sends or group assigns. `buses.py` here copies the file's most common bus of the same width, and fills the new band from the most common values in the file.

The editor writes `(02, 10)` = 60.0 and `(02, 02)` = 0 in the new aux band of every input, group and talkback strip. A session that the Session Maker built holds other values in its existing bands. The copied bus and the most common values then differed from the editor's in 42 objects. The differing slots were the two sends above in every input, group and talkback strip, and the key-route and view slots of the new aux. SD12 at V2242.

The rules, matched against the editor on the SD12 at V1619 and V2242 and the Quantum 225 at V2242:

- Read the default session of the same console and build. Take the new bus from its strip of the same kind and width. Take a right leg from a right leg.
- For each slot of the new band in the other strips, take the value of the same (module, param) in the lowest band of the default session's strip of the same kind.
- Give the new bus's own per-bus runs the same default values.
- Without a default session for the console and build, copy the most common bus. The result can differ from the editor's.

The Quantum 225 captures matched under both readings, because the buses of that session already held the default values.

## Session name

The site engine renames a session by changing section 0 only ([`FORMAT.md`](FORMAT.md), "Session name"). It refuses a name over 64 characters, a name with a character outside printable latin-1 (32 to 126 and 160 to 255), a name equal to the old one, and a file whose section 0 does not start with `00 00`. A 64-character name is proven in two editors. Nothing longer was tested.

## Guards this folder does not have yet

These stop a bad file in the web engine. The scripts here do not do them.

1. Path limits: refuse on input paths, not channels, with the pool rules for Quantum 5, SD5 and SD7. `consoles.py` still caps channels. A warning when a file that is already over opens.
2. Option keys: `sd12_96` and `sd11i`, read from header `0x25` bit `0x10`.
3. Header console check: refuse a file the target editor would replace with the empty default.
4. 48V: do not write 48V on the SD7 and Quantum 7 Local I/O Mic/Lin inputs.
5. MADI links: `MADI_LINKS` has only SD9 and SD12. Add SD8, Quantum 225, SD5 and SD7.
6. Inserts: no insert write op exists here. Its rules are the second-insert refusal on SD9 and SD11, the 32 mono post-fader cap, the tap fix-up, the refusal of a Chilli 6 and Naga 6 stereo pair, and clearing inserts on a remove or a width change.
7. FX: `WIDE_ENGINE` for TenTap, and the re-pack on add and remove.
8. Sibling files: refuse an SD8 file for an SD10, or an SD10 file for an SD8.
9. Device names: refuse a device type the target build's editor does not name.
10. Bank bays: `busside.py` reads bays for `Q2` and `SDC` only, as 3 layers of 4 buttons. The site engine reads ten families, each with its own layers and buttons (model READMEs).
11. Bank moves: no op moves a bank here. Follow the rules under "Fader banks". Keep the 211 tail copy equal and each layer's shown button on a bank.
12. Bank carry: no console swap exists here. The rules are under "Fader banks on a console swap".
13. Snapshots: the tools refuse structural edits on a session with snapshots and cannot clear them. Follow the rules under "Clearing snapshots". Do not clear on a console and build that has no capture.
14. Session name: `set_notes` writes up to 255 bytes, and only 64 characters are proven to show in full. Cap the name at 64 and change nothing but section 0.
15. Name length: `ses.rename` takes any `max_len` up to 31 for any console and build. Allow more than 8 characters only on the Quantum 112 and Quantum 225 at V2242, the two pairs whose editors loaded names of 31 characters on 2026-10-31 ([`quantum/README.md`](../quantum/README.md)).
16. Preset library: `fx.library()` finds the next entry by pattern and takes one strip and no note per entry. Walk the layout in [`FORMAT.md`](FORMAT.md) ("FX units, sends, buses and patch") and require the last entry to end where section 219 ends. A unit stores its preset's index in that list, so a missed strip moves every later preset.
17. Snapshot settings: no op writes a snapshot's name, note, number, skip, lock, recall time or duration. Follow "Settings of one snapshot" in [`snapshots.md`](snapshots.md) and the refusals under "Editing one snapshot".
18. Delete and Insert New: no op deletes or stores a snapshot. Follow "Delete a snapshot, as the editor does it" and "Insert New, as the editor does it" in [`snapshots.md`](snapshots.md), not the first steps of those recipes. Refuse on setlists, on the only snapshot, on scope flags or crossfade times in the current snapshot, and on a number gap that no capture covers.
19. Never-kept params: leave `7b` out of the states of strip type `07` too ([`snapshots.md`](snapshots.md), "Params a snapshot never keeps").
20. Restructure with snapshots: `buses.restructure` and `edit.py` refuse a session with snapshots, and the scripts here do not rebuild section 210 after a structure change. Lift the refusal only for the kinds and pairs under "Restructure with snapshots", and rebuild section 210 by the rules in [`snapshots.md`](snapshots.md).
21. New buses: `buses.restructure` copies the file's most common bus and its most common send values. Take the new bus and the values of its new band from the default session of the same console and build ("New buses start from the default strip").
22. Sample rate key: no op sets the rate. Follow "Sample rate keys" in [`session-structure.md`](session-structure.md). Write header 0x77, header 0x87 and the section 246 records in one change, only for a console, build, direction and snapshot state with an editor capture. Refuse a session with Copy Audio presets, the SD12 (the editor also removes 48 USB sockets at 96 kHz), the SD5 and the SD7.
23. Racks: `patch.remove_device` and `patch.replace_device` clear the output route (`0e/fe`) of a bus that fed a socket of the removed rack, also when the bus fed another socket. Run `sends._fix_bus_route` on every bus side after each. Refuse an `add_rack` whose info says `connected` is False. See [`io-patch.md`](io-patch.md).
24. Patch and snapshots: the `patch` op writes the live copy on a session with snapshots, and the next recall brings the snapshot's input routes back. Refuse the patch there, as the site engine does, or warn in those words ([`io-patch.md`](io-patch.md), "Snapshots"). `sends.patch_output` takes a group, matrix or Master output, and only aux outputs are proven on a rack socket.
25. Bus processing: no op writes it. Follow [`bus-processing.md`](bus-processing.md): trim -20 to +60 dB, delay 0 to 1300 ms, never a band off, a shelf only where the console holds one, bands 5 to 8 as bells, both sides of a stereo bus. Write only for a console and build with an editor load.
26. Strip view on SD: `validate.py` does not read the view bytes, and `edit.py` refuses only a new Mustard view on SD. Report a bank slot with the Mustard view (2) in an SD file as an error. No SD file read breaks the rule (17 sessions), and the SD10 program breaks the strip.
