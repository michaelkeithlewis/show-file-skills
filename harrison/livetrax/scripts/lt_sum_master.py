#!/usr/bin/env python3
"""Fix an existing LiveTrax session (CLOSED in LiveTrax) for stereo playback with VSC off:
every track feeds Master, and Master out goes to 1-2 on the Mac's own outputs.

  lt_sum_master.py IN.ardour [OUT.ardour] [--skip "2-Mix" --skip "Drum Rec" ...] [--monitor-device NAME ...]
--skip names tracks to leave off Master (2-mix and board-stem record tracks double the stems).
"""
import argparse, xml.etree.ElementTree as ET
from lt_template import MONITOR_DEVICES

ap = argparse.ArgumentParser()
ap.add_argument("inp"); ap.add_argument("out", nargs="?")
ap.add_argument("--skip", action="append", default=[])
ap.add_argument("--monitor-device", action="append", default=None)
a = ap.parse_args()
t = ET.parse(a.inp); R = t.getroot().find("Routes")
master = [x for x in R if "MasterOut" in x.find("PresentationInfo").get("flags", "")][0]
mi = [p for i in master.findall("IO") if i.get("direction") == "Input" for p in i.findall("Port")]
mo = [p for i in master.findall("IO") if i.get("direction") == "Output" for p in i.findall("Port")]
n = 0
for rt in R:
    if rt is master or rt.get("name") in a.skip or rt.get("default-type") != "audio":
        continue
    outs = [p for i in rt.findall("IO") if i.get("direction") == "Output" for p in i.findall("Port")]
    for k, p in enumerate(outs[:2]):
        if not any(c.get("other") == mi[k].get("name") for c in p):
            ET.SubElement(p, "Connection", {"other": mi[k].get("name")})
        if not any(c.get("other") == p.get("name") for c in mi[k]):
            ET.SubElement(mi[k], "Connection", {"other": p.get("name")})
    n += bool(outs)
for k, p in enumerate(mo[:2]):
    for d in a.monitor_device or MONITOR_DEVICES:
        f = "CoreAudio;;" + d
        if not any(c.get("for") == f and c.get("other") for c in p):
            for c in [c for c in p if c.get("for") == f]:
                p.remove(c)
            ET.SubElement(p, "ExtConnection", {"for": f})
            ET.SubElement(p, "ExtConnection", {"for": f, "other": "system:playback_%d" % (k + 1)})
ET.indent(t, "  "); t.write(a.out or a.inp, encoding="UTF-8", xml_declaration=True)
print("%d tracks on Master, Master out -> %s" % (n, ", ".join(a.monitor_device or MONITOR_DEVICES)))
