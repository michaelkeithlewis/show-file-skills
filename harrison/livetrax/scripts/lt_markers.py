#!/usr/bin/env python3
"""Put song/section markers into a LiveTrax 3 session (.ardour). The session must be CLOSED in LiveTrax,
or LiveTrax overwrites the file on its next save.

  lt_markers.py SESSION.ardour MARKERS.csv [--out OUT.ardour] [--keep]

MARKERS.csv: header "time,name"; time is seconds or m:ss / h:mm:ss from session start. Markers are
numbered "01 Name" in time order. Existing plain markers (IsMark) are replaced unless --keep.
Find the times with song_markers.py (runs on the Mac where the audio is).
"""
import argparse, csv, time
import xml.etree.ElementTree as ET

SC = 282240000


def secs(t):
    p = [float(x) for x in t.strip().split(":")]
    v = 0.0
    for x in p:
        v = v * 60 + x
    return v


def add_markers(root, marks, keep=False):
    """marks = [(seconds, name)]. Returns the count written."""
    loc = root.find("Locations")
    if not keep:
        for l in list(loc):
            if l.get("flags") == "IsMark":
                loc.remove(l)
    n = int(root.get("id-counter"))
    st = str(int(time.time()))
    for i, (s, nm) in enumerate(sorted(marks)):
        a = "a%d" % round(s * SC)
        ET.SubElement(loc, "Location", {"id": str(n + i), "name": "%02d %s" % (i + 1, nm), "start": a, "end": a,
                                        "flags": "IsMark", "locked": "0", "timestamp": st, "cue": "0"})
    root.set("id-counter", str(n + len(marks) + 10))
    return len(marks)


def read_csv(path):
    return [(secs(r["time"]), r["name"].strip()) for r in csv.DictReader(open(path, newline="")) if r.get("time")]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("session"); ap.add_argument("markers")
    ap.add_argument("--out"); ap.add_argument("--keep", action="store_true")
    a = ap.parse_args()
    tree = ET.parse(a.session)
    k = add_markers(tree.getroot(), read_csv(a.markers), a.keep)
    ET.indent(tree, "  ")
    tree.write(a.out or a.session, encoding="UTF-8", xml_declaration=True)
    print("wrote %d markers to %s" % (k, a.out or a.session))
