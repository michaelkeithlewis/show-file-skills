#!/usr/bin/env python3
"""Find songs in a rehearsal take as loud stretches.

usage: song_regions.py TAKE.wav
prints JSON [[start_s, end_s], ...]
"""
import json, subprocess, sys
import numpy as np

WIN_S, MERGE_S, MUSIC_MIN_S, EDGE_MAX_S = 5.0, 12.0, 45.0, 60.0


def levels(path):
    sr = 8000
    raw = subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-i", path, "-ac", "1", "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    x = np.frombuffer(raw, np.float32)
    w = int(sr * WIN_S)
    n = len(x) // w
    return list(20 * np.log10(np.sqrt((x[: n * w].reshape(n, w) ** 2).mean(1)) + 1e-9))


def regions(lv):
    if len(lv) < 6:
        return []
    band = sorted(lv)[int(0.95 * (len(lv) - 1))]
    loud = min(max(band - 9.0, -45.0), -18.0)
    edge = loud - 8.5
    core = []
    for i, v in enumerate(lv):
        if v > loud:
            t0 = i * WIN_S
            if core and t0 - core[-1][1] <= MERGE_S:
                core[-1][1] = t0 + WIN_S
            else:
                core.append([t0, t0 + WIN_S])
    out = []
    for a, b in core:
        if b - a < MUSIC_MIN_S:
            continue
        i = int(round(a / WIN_S))
        while i > 0 and lv[i - 1] > edge and a - (i - 1) * WIN_S <= EDGE_MAX_S:
            i -= 1
        j = int(round(b / WIN_S))
        while j < len(lv) and lv[j] > edge and (j + 1) * WIN_S - b <= EDGE_MAX_S:
            j += 1
        s0, e0 = i * WIN_S, j * WIN_S
        if out and s0 <= out[-1][1] + MERGE_S:
            out[-1][1] = max(out[-1][1], e0)
        else:
            out.append([s0, e0])
    return out


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    print(json.dumps(regions(levels(sys.argv[1]))))
