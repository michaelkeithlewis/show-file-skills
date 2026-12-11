#!/usr/bin/env python3
"""Snapshot markers from an Ardour / LiveTrax session, in the take file's own time.

usage: session_markers.py SESSION.ardour TAKE_BASENAME FILE_DURATION_S [--map names.json]
prints JSON [[time_s, title_or_null, raw_name], ...]
"""
import argparse, json, re, sys
from difflib import SequenceMatcher

RATES = (282240000, 508032000, 56448000)


def ticks(v):
    m = re.match(r"a(-?\d+)", v or "")
    return int(m.group(1)) if m else None


def attr(a, k):
    m = re.search(rf' {k}="([^"]*)"', a)
    return m.group(1) if m else None


def title_for(raw, names):
    k = re.sub(r"^\s*\+?\d+(\.\d+)?\s*[-:.]?\s*", "", raw.strip()).upper()
    if not k.strip("-= "):
        return None
    up = {n.upper(): t for n, t in names.items()}
    if k in up:
        return up[k]
    if not up:
        return raw.strip()
    best = max(up, key=lambda m: SequenceMatcher(None, k, m).ratio())
    return up[best] if SequenceMatcher(None, k, best).ratio() >= 0.8 else None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("session")
    ap.add_argument("take")
    ap.add_argument("duration", type=float)
    ap.add_argument("--map")
    a = ap.parse_args()
    names = json.load(open(a.map)) if a.map else {}
    xml = open(a.session, encoding="utf-8", errors="replace").read()
    reg = None
    for m in re.finditer(r"<Region ([^>]*)>", xml):
        r = " " + m.group(1)
        nm, ln = attr(r, "name"), re.search(r' length="(a\d+)@(a\d+)"', r)
        if nm and ln and nm.startswith(a.take):
            cand = (ticks(ln.group(1)), ticks(ln.group(2)), ticks(attr(r, "start")) or 0)
            if cand[1] or reg is None:
                reg = cand
    if not reg:
        sys.exit(f"no region for {a.take} in the session")
    length, pos, start = reg
    rate = min(RATES, key=lambda x: abs(length / x - a.duration))
    out = []
    for m in re.finditer(r"<Location ([^>]*)/?>", xml):
        r = " " + m.group(1)
        if "IsMark" not in r or "IsSessionRange" in r:
            continue
        nm, t = attr(r, "name"), ticks(attr(r, "start"))
        if nm is None or t is None:
            continue
        nm = nm.replace("&amp;", "&")
        out.append([round((t - pos + start) / rate, 2), title_for(nm, names), nm])
    print(json.dumps(sorted(out), indent=1))


if __name__ == "__main__":
    main()
