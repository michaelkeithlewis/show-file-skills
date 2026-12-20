# X32 / M32 scenes

Notes on Behringer X32 and Midas M32 scene files (`.scn`, firmware 2.x to 4.13). An X32 scene is a text file of
OSC-style paths with positional tokens. This folder is documentation only: there is no reader or writer yet.

The notes were contributed by markcarlberg. Most of them are desk research (the unofficial X32/M32 OSC Remote
Protocol document, Behringer's quick start guide and X32 RACK manual) checked against real scene files. Only a
few facts were moved by a single save. `references/FORMAT.md` labels each line with its source.

## What is documented

| File | Content |
|---|---|
| `references/FORMAT.md` | Container, value grids and spellings, strip paths, enumerations, routing and head amps, outputs, desk-wide nodes, effects, firmware line sets, what X32-Edit writes |
| `references/editor-acceptance.md` | What X32-Edit and X-AIR-Edit accept, refuse or silently drop when they load a generated scene |

## Safety

The format is not documented by Behringer. Never load a generated scene straight into a desk. Open it in
X32-Edit, check it, save it from X32-Edit, and load only that save. Do the first load at prep, never at the show.

## What we know

- Membership bitfields (`%` then bits, as in `/ch/NN/grp`) read with the rightmost character as group 1, for
  DCAs and mute groups. Proven by a save.
- `/config/solo`: the solo follows select and select follows solo switches, monitor level, mute and PFL dim
  sit at the token positions in `references/FORMAT.md`. Proven by X32-Edit saves.
- `/config/talk/A` and `/B` order their first three tokens level, dim, latch, not the level, latch, dim of the
  protocol doc. Proven by X32-Edit saves.
- Node token positions that held a non-default value in a firmware 4.0 export are proven by that save.
- The contents of the X32-Edit 4.x "Initialize Settings > Mixer" scene (`references/FORMAT.md`, "What X32-Edit
  writes"). Proven by the editor save.
- A scene that lists the global sections before the channel blocks loads in X32-Edit with all channel processing discarded and no error. Proven by loading generated scenes (2026-08-13).
- Firmware 2.7 scenes put the channel blocks last and firmware 4.0 scenes put them first. Proven by five desk-written scenes that round-trip byte-identical in their own order.
- A partial scene loads in X32-Edit, and channels it has no records for keep the editor state. Proven by a load (2026-08-23).

### Contributor notes, proven 2026-11-01 to 2026-12-06

- X32-Edit 4.3.0 refuses chorus, flanger, the pitch shifters, rotary and Stereo Delay in racks 5-8 as it refuses the reverbs, and keeps the rack's earlier type with no message (saves).
- X32-Edit 4.3.0 saves effect values on its own steps: pre-delay in 2 ms steps (0-200 ms), decay log on 50 steps, high cuts log 200 Hz-20 kHz on 50, low cuts log 10-500 Hz on 50; a value between steps goes to the nearer, a tie upward (saved racks).
- X32-Edit 4.3.0 takes a linked pair's send on and level from the even half: a file with only the odd half's send set came back off (load and save).
- An effect type change resets the rack's parameters to that type's defaults (X32-Edit 4.3.0 save).

### Desk notes, proven 2026-12-02

One OSC session on a full-size X32, firmware 4.09, X-USB card, no stage box. Each value was written down before it
was changed and put back after. Details in `references/FORMAT.md` under "On a desk".

- The odd send's tap feeds both buses of a pair, linked or not (meters).
- `POST` and `GRP` sends follow the strip fader; `IN/LC` and `PRE` do not (meters).
- Pan follow gives a send the strip's pan on a linked pair, and leaves the stored send pan alone (meters).
- Bus and main sends to matrices take taps `IN/LC` to `POST` only; the desk ignores `GRP` there.
- The channel digital trim acts only with HA Gain Split on, and takes ±18 dB (meters).
- The talkback destination bits for Mix 1-12 (desk screen).

## From the protocol doc and the manual

These come from published documents and are consistent with real scenes, but no single save moved them.

- The value grids and spellings for frequency, Q, gain, fader, send, pan, trim and dynamics times.
- The scene node list. Real files match it except the `/-stat/*` lines and `grp` on matrices and mains.
- The X32 quick start guide says an insert on a bus, main or matrix swaps between pre-EQ and post-EQ.
- FX 1-4 parameter order follows the parser published with the protocol doc.
- Head amp gain moves in 0.5 dB steps: a one-pixel drag in M32-Edit 4.4.0 offline took `/headamp/000` from +2.5 to +3.0, and one mouse wheel step moved it 2.5 dB (save). The channel delay `/ch/NN/delay` stores milliseconds to one decimal: 17.9 ms (shown with 20.1 ft and 6.14 m) saved as `OFF  17.9` (save). M32-Edit writes the same `#4.0#` scene text.

## What we don't know

- Head amp gain step: 0.5 dB or 0.1 dB. A +22.5 dB value in a file rules out 1 dB.
- Older exports may store the ratio as an index into the ratio list. Not seen yet.
- `/config/solo` token 12 (delay on) is placed by order, not by a save.
- Whether GRP ignores the stored send level and pan, and whether it follows the strip pan into a linked pair.
  A desk showed that it follows the strip fader (2026-12-02); level and pan were not measured.
- The unit of the DLY offset (read as ms).
- Whether a 2.x or 3.x desk loads a `#4.0#` scene or `AUX/CR` and `AUX/TB` blocks, and whether 4.00-4.05 ignore
  the 4.06 `grp` lines.
- Where the gate and compressor sit relative to a channel insert at PRE and POST.
- `AUXn` inserts as Aux Out n / Aux In n loops: from the manual, no file uses one.
- Parameter order of ENH/ENH2, P1A/P1A2 and PQ5/PQ5S.
- Whether a forum report that a 4.x update wipes stored scenes, snippets and libraries is true.
- No 1.x scene and no `.shw` or `.snp` file has been examined.

## Session notes

*Add a dated line here after every session: `YYYY-MM-DD, firmware, what you found.`*

- 2026-11-07, M32-Edit 4.4.0 offline, one-change scene saves: head amp step 0.5 dB, channel delay in ms.
- 2026-08-13, X32-Edit (version not recorded), a generated scene that lists the global sections before the channel blocks loaded with all channel processing discarded and no error (`references/editor-acceptance.md`).
- 2026-08-14, X32 and M32 firmware 2.7 and 4.0, desk-written scenes: 2.7 puts the channel blocks last and 4.0 puts them first, and five scenes covering both orders round-trip byte-identical when the source order is kept.
- 2026-08-23, X32-Edit (version not recorded), a generated partial scene showed names, colours, a pair badge and EQ, gate and compressor on the channels it carried, and the editor kept its own state on the rest.
- 2026-12-06, X32-Edit 4.3.0, contributor notes: racks 5-8 refusals, effect steps, linked pair sends, type change resets, from saves and loads.
- 2026-12-02, X32 firmware 4.09, X-USB card, no stage box, OSC on a desk: pair taps, GRP and the strip fader, pan follow, matrix send taps, trim and HA Gain Split, talkback bits.

## Credits

Cross-desk format notes in this folder are by [markcarlberg](https://github.com/markcarlberg). The desk notes from
an X32 on firmware 4.09 are by [Matías Barrios](https://github.com/matiasbarrios). Full list: [Contributors](https://github.com/michaelkeithlewis/show-file-skills#contributors).
