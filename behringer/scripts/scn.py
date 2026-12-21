#!/usr/bin/env python3
"""Read Behringer X-Air scene files (.scn).

usage: scn.py show FILE
       scn.py dump FILE [--node REGEX]
       scn.py roundtrip FILE [OUT]

show prints the input channels. dump prints every node as JSON, tokens named where the node map is proven.
roundtrip writes the parsed scene back and exits 1 unless the bytes match the input.
"""
import json, re, sys

CH = r"/ch/(?:0[1-9]|1[0-6])"
RTN = r"/rtn/(?:[1-4]|aux)"
BUS = r"/bus/[1-6]"
CH_BUS = r"(?:" + CH + "|" + BUS + ")"
CH_RTN = r"(?:" + CH + "|" + RTN + ")"
CH_RTN_BUS = r"(?:" + CH + "|" + RTN + "|" + BUS + ")"
DYN = ["on", "mode", "det", "env", "thr", "ratio", "knee", "mgain", "attack", "hold", "release", "mix", "keysrc", "auto"]

XAIR = [
    (CH + "/config", ["name", "color", "insrc", "rtnsrc"]),
    (RTN + "/config", ["name", "color", "rtnsrc"]),
    (r"(?:" + BUS + r"|/lr|/dca/[1-4]|/fxsend/[1-4])/config", ["name", "color"]),
    (CH + "/preamp", ["rtntrim", "rtnsw", "invert", "hpon", "hpf"]),
    (RTN + "/preamp", ["rtntrim", "rtnsw"]),
    (CH + "/gate", ["on", "mode", "thr", "range", "attack", "hold", "release", "keysrc"]),
    (CH + "/(?:gate|dyn)/filter", ["on", "type", "f"]),
    (CH_BUS + "/dyn", DYN),
    (CH_BUS + "/insert", ["on", "sel"]),
    (CH + "/eq", ["on"]),
    (BUS + "/eq", ["on", "mode"]),
    (CH + "/eq/[1-4]", ["type", "f", "g", "q"]),
    (BUS + "/eq/[1-6]", ["type", "f", "g", "q"]),
    (CH_RTN_BUS + "/mix", ["on", "fader", "lr", "pan"]),
    (CH_RTN + "/mix/0[135]", ["level", "grpon", "tap", "pan"]),
    (CH_RTN + "/mix/(?:0[246-9]|10)", ["level", "grpon", "tap"]),
    (CH + "/grp", ["dca", "mute"]),
    (CH + "/automix", ["group", "weight"]),
    (r"/dca/[1-4]", ["on", "fader"]),
]
XAIR = [(re.compile(p + r"\Z"), names) for p, names in XAIR]

TOKEN = re.compile(r'"[^"]*"|\S+')


class Refused(Exception):
    pass


def tokenize(text):
    return TOKEN.findall(text)


def unquote(token):
    return token[1:-1] if len(token) >= 2 and token[0] == token[-1] == '"' else token


def names_for(path):
    for pattern, names in XAIR:
        if pattern.match(path):
            return names
    return None


class Line:
    def __init__(self, raw):
        self.raw = raw
        tokens = tokenize(raw.rstrip("\r"))
        self.path = tokens[0] if tokens else ""
        self.tokens = tokens[1:]

    def values(self):
        names = names_for(self.path)
        if names is None or len(names) != len(self.tokens):
            return None
        return dict(zip(names, (unquote(t) for t in self.tokens)))


class Scene:
    def __init__(self, data):
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            raise Refused("This is not a text scene file.")
        raws = text.split("\n")
        self.trailing_newline = raws[-1] == ""
        if self.trailing_newline:
            raws.pop()
        if raws and raws[0].startswith("#"):
            raise Refused("This is an X32 or M32 scene; only X-Air scenes are read so far.")
        self.lines = [Line(r) for r in raws]
        if not any(l.path in ("/lr/config", "/lr/mix") for l in self.lines):
            raise Refused("This file has no X-Air main bus (/lr), so it is not read as an X-Air scene.")
        self.model = "xair"

    def node(self, path):
        for line in self.lines:
            if line.path == path:
                return line
        return None

    def to_bytes(self):
        text = "\n".join(l.raw for l in self.lines)
        if self.trailing_newline:
            text += "\n"
        return text.encode("utf-8")


def read(path):
    with open(path, "rb") as f:
        return Scene(f.read())


def dump(scene, pattern=None):
    want = re.compile(pattern) if pattern else None
    nodes = []
    for line in scene.lines:
        if not line.path or (want and not want.search(line.path)):
            continue
        values = line.values()
        entry = {"path": line.path}
        if values is None:
            entry["tokens"] = [unquote(t) for t in line.tokens]
        else:
            entry["values"] = values
        nodes.append(entry)
    return {"model": scene.model, "nodes": nodes}


def show(scene):
    rows = []
    for n in range(1, 17):
        ch = "/ch/%02d" % n
        config = (scene.node(ch + "/config") or Line(ch)).values() or {}
        mix = (scene.node(ch + "/mix") or Line(ch)).values() or {}
        dyn = (scene.node(ch + "/dyn") or Line(ch)).values() or {}
        rows.append([
            "%02d" % n,
            config.get("name", "?"),
            config.get("color", "?"),
            config.get("insrc", "?"),
            mix.get("on", "?"),
            mix.get("fader", "?"),
            mix.get("lr", "?"),
            dyn.get("on", "?"),
        ])
    head = ["ch", "name", "colour", "source", "on", "fader", "LR", "comp"]
    widths = [max(len(str(r[i])) for r in rows + [head]) for i in range(len(head))]
    out = []
    for r in [head] + rows:
        out.append("  ".join(str(v).ljust(w) for v, w in zip(r, widths)).rstrip())
    return "\n".join(out)


def main(argv):
    if len(argv) < 3 or argv[1] not in ("show", "dump", "roundtrip"):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    command, path = argv[1], argv[2]
    try:
        scene = read(path)
    except Refused as e:
        print(e, file=sys.stderr)
        return 1
    if command == "show":
        print(show(scene))
        return 0
    if command == "dump":
        pattern = argv[4] if len(argv) > 4 and argv[3] == "--node" else None
        print(json.dumps(dump(scene, pattern), indent=2, ensure_ascii=False))
        return 0
    with open(path, "rb") as f:
        original = f.read()
    rebuilt = scene.to_bytes()
    if len(argv) > 3:
        if argv[3] == path:
            print("Refusing to overwrite the input file.", file=sys.stderr)
            return 1
        with open(argv[3], "wb") as f:
            f.write(rebuilt)
    if rebuilt != original:
        print("The rebuilt scene differs from the input.", file=sys.stderr)
        return 1
    print("Round trip identical: %d lines, %d bytes." % (len(scene.lines), len(rebuilt)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
