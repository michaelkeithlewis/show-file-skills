# Behringer

Tools and notes for Behringer scene files. One engine serves every model that shares the scene text grammar. Today
it reads X-Air scenes; X32 and M32 scenes are refused until their node map is proven on a desk.

| Folder | What is there |
|---|---|
| [`x-air/`](x-air/README.md) | XR18, XR16 and XR12 scenes: notes, and the node map the reader uses |
| [`x32/`](x32/README.md) | X32 and M32 scenes: notes only |
| [`wing/`](wing/README.md) | WING snapshots: notes only |

## Quick start

```
python3 scripts/scn.py show examples/xair-minimal.scn
python3 scripts/scn.py dump examples/xair-minimal.scn --node '^/ch/01/'
python3 scripts/scn.py roundtrip my-scene.scn
```

## How the reader works

- A line is a path and tokens split on whitespace. A quoted run is one token, so names with spaces stay whole.
- Each line keeps its original text. Writing a scene back puts out the same bytes: column padding, CRLF or LF, and a
  missing final newline all survive. `roundtrip` checks this.
- Token names come from a table of path patterns. A pattern goes in the table only after each of its tokens was moved
  alone on a mixer and seen in the `/node` line (`x-air/references/FORMAT.md`, "Node token order"). If a line has
  another token count than its pattern, its tokens come out unnamed rather than misnamed.
- A file is read as X-Air when it has `/lr/config` or `/lr/mix`. A file whose first line starts with `#` is an X32 or
  M32 scene and is refused.
- Values are printed as the scene spells them (`-oo`, `+9.0`, `1k97`). Nothing is converted to numbers yet.

## Status

- Reader: X-Air, XR18 firmware 1.26 scenes saved by X-AIR-Edit 1.8.1. One real scene round-trips byte for byte.
- Writer and checker: not started.

## Credits

The reader and the X-Air node map are by [Matías Barrios](https://github.com/matiasbarrios). Full list:
[Contributors](https://github.com/michaelkeithlewis/show-file-skills#contributors).
