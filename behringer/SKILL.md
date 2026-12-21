---
name: behringer-scenes
description: Read Behringer X-Air scene files (.scn) for the XR18, XR16 and XR12 without X-AIR-Edit open - list the input channels (name, colour, source, on, fader, LR, compressor) and dump every node as JSON, with tokens named where the node map was proven on an XR18. Trigger on "X-Air", "XR18", "XR16", "XR12", "X18", "X-AIR-Edit", ".scn", "what is in this X-Air scene", "list the channels of this XR18 scene". NOT for X32, M32 or WING files, not for writing scenes, and not for live mixer control.
---

# Behringer scenes

An X-Air scene is a text file: one node per line, a path, then positional tokens. Format notes and the test behind
every fact: `x-air/references/FORMAT.md`. Requires Python 3.8 or later and nothing else.

## Safety rules

1. Read only. Nothing here writes a scene a mixer will load.
2. `roundtrip` refuses to overwrite its input.
3. A token is named only where the node map was proven on a mixer. Every other node comes out as unnamed tokens.
   Never guess a name for one.
4. X32 and M32 scenes (a `#...#` header on line 1) are refused for now.

## Commands

```
python3 scripts/scn.py show FILE
python3 scripts/scn.py dump FILE [--node REGEX]
python3 scripts/scn.py roundtrip FILE [OUT]
```

- `show`: the 16 input channels, one line each.
- `dump`: every node as JSON. `values` where the token names are proven, `tokens` where they are not.
- `roundtrip`: parses the scene, writes it back and exits 1 unless the bytes match. Run it on any new scene before
  trusting the reader with it.
