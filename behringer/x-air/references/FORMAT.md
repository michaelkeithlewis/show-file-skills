# X-Air scene format

Notes on the X-Air scene (`.scn`) text. Only the channel compressor is covered so far. Each line says where it
comes from:

| Label | Meaning |
|---|---|
| desk | Read on a running XR18 over OSC: a value written to the mixer, then the line the mixer prints for that node with `/node`. |
| saved file | A `.scn` saved with X-AIR-Edit 1.8.1 from the same XR18 state as the desk readings. |
| unconfirmed | A reading that fits what was seen. Treat it as a guess until a save settles it. |

`/node ,s ch/NN/dyn` makes the mixer answer with one text line: the path, then positional tokens, the same
grammar as an X32 scene line. A scene saved from the same mixer state prints the 16 channel compressor lines
byte for byte as `/node` answers them, spacing included. (desk, saved file)

The saved scene has no `#...#` header line: it opens with `/config/chlink`. Lines end in LF. (one X-AIR-Edit 1.8.1 save)

## Channel compressor, `/ch/NN/dyn`

Token order from 0 after the path: on, mode, detector, envelope, threshold, ratio, knee, makeup gain, attack,
hold, release, mix, key source, auto. Factory line on firmware 1.26:

`/ch/16/dyn OFF COMP PEAK LOG 0.0 3.0 1 0.00 10 10.0 151 100 SELF OFF`

Each value below was written as an OSC float from 0 to 1 (an integer for ratio) on one channel and read back in
the `/node` line. XR18, firmware 1.26. (desk)

| Token | Range and law | Points seen (OSC value: printed) | Spelling |
|---|---|---|---|
| threshold | -60 to 0 dB, linear, 0.5 dB steps | 0: `-60.0`, 0.25: `-45.0`, 0.5: `-30.0`, 0.75: `-15.0`, 0.9917: `-0.5`, 1: `0.0` | one decimal, zero unsigned |
| ratio | integer index 0-11 into `1.1 1.3 1.5 2.0 2.5 3.0 4.0 5.0 7.0 10 20 100` | every index | one decimal up to 7.0, then no decimal (`10`, `20`, `100`) |
| knee | 0 to 5, linear | 0: `0`, 0.2: `1`, 0.4: `2`, 0.6: `3`, 1: `5` | integer |
| makeup gain | 0 to 24 dB, linear | 0: `0.00`, 0.25: `6.00`, 0.2708: `6.50`, 0.5: `12.0`, 1: `24.0` | two decimals below 10, one from 10 |
| attack | 0 to 120 ms, linear | 0: `0`, 0.0833: `10`, 0.25: `30`, 0.5: `60`, 1: `120` | integer |
| hold | 0.02 to 2000 ms, log | 0: `0.02`, 0.25: `0.36`, 0.54: `10.0`, 1: `2000` | as printed |
| release | 5 to 4000 ms, log | 0: `5`, 0.25: `27`, 0.51: `151`, 0.75: `752`, 1: `4000` | integer |
| mix | 0 to 100 %, 2 % steps | 0: `0`, 0.02: `2`, 0.1: `10`, 0.12: `12`, 0.3: `30`, 0.5: `50`, 0.98: `98`, 1: `100` | integer |

- Mix moves in 2 % steps, not the 5 % steps of the X32 table. 0.12 and 0.98 were kept as written. 0.05, halfway
  between two steps, was stored as 0.04 and printed `4`. (desk)
- Threshold, ratio, knee, makeup, attack, hold and release print the same values as the X32 table in
  [`behringer/x32/references/FORMAT.md`](../../x32/references/FORMAT.md). Ratio spells 10, 20 and 100 with no
  decimal here. (desk)
- Mode, detector, envelope, key source and auto sit at tokens 1, 2, 3, 12 and 13: each moved alone on bus 6, whose
  `/bus/6/dyn` line has the channel's layout. Seen spellings: `COMP`/`EXP`, `PEAK`/`RMS`, `LOG`/`LIN`, `SELF`/`Ch01`,
  `OFF`/`ON`. On a channel they were not moved. (desk)

## Node token order

Each address below was changed alone on the XR18 (channel 16, return 4, bus 6, DCA 4, FX send 4), the `/node` line
was read to see which token moved, and the value was put back and read again. Tokens are named by the OSC address
that moved them. Firmware 1.26, 2026-12-20. Only one strip of each kind was moved; the others share its line
shape. (desk)

| Node | Tokens from 0 |
|---|---|
| `/ch/NN/config` | `name`, `color`, `insrc`, `rtnsrc` (`"" 0 In16 U16`) |
| `/rtn/N/config`, `/rtn/aux/config` | `name`, `color`, `rtnsrc` (`U0708`) |
| `/bus/N/config`, `/lr/config`, `/dca/N/config`, `/fxsend/N/config` | `name`, `color` |
| `/ch/NN/preamp` | `rtntrim`, `rtnsw`, `invert`, `hpon`, `hpf` |
| `/rtn/N/preamp` | `rtntrim`, `rtnsw` |
| `/ch/NN/gate` | `on`, `mode`, `thr`, `range`, `attack`, `hold`, `release`, `keysrc` |
| `/ch/NN/gate/filter`, `/ch/NN/dyn/filter` | `on`, `type`, `f` (type prints a Q such as `3.0`, or `LC6`) |
| `/ch/NN/dyn`, `/bus/N/dyn` | as in the compressor section above |
| `/ch/NN/insert`, `/bus/N/insert` | `on`, `sel` (`OFF`, `Fx1A` ...) |
| `/ch/NN/eq` | `on` |
| `/bus/N/eq` | `on`, `mode` (`PEQ`, `GEQ`) |
| `/ch/NN/eq/B`, `/bus/N/eq/B` | `type`, `f`, `g`, `q` (band 1 moved on each) |
| `/ch/NN/mix`, `/rtn/N/mix`, `/bus/N/mix` | `on`, `fader`, `lr`, `pan` |
| `/ch/NN/mix/01`, `03`, `05`, and the same on returns | `level`, `grpon`, `tap`, `pan` |
| `/ch/NN/mix/02`, `04`, `06`, `07` to `10` | `level`, `grpon`, `tap` |
| `/ch/NN/grp` | `dca`, `mute`: `%` then bits, rightmost bit group 1 |
| `/ch/NN/automix` | `group` (`OFF`, `X` ...), `weight` |
| `/dca/N` | `on`, `fader` |

- Colour is a number on X-Air (`0`, `3`, `6`), not the X32's colour codes. No config line has an icon. (desk)
- The even send of a pair has a tap of its own in the file: `/ch/16/mix/02/tap` moved token 2 of the even line.
  On the X32 the even send has none. Whether the mixer uses it apart from the odd tap was not measured. Only the
  odd send carries pan. (desk)
- Sends 07 to 10 carry no pan: `/ch/16/mix/07/pan` does not answer. (desk)
- `/headamp/NN`, `/lr/mix`, `/lr/dyn`, `/lr/insert`, the returns' EQ and groups, the buses' groups and dynamics
  filter, `/fx/*`, `/routing/*` and `/config/*` were not moved. The reader gives their tokens unnamed. (unconfirmed)
