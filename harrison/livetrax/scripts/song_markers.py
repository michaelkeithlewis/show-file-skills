#!/usr/bin/env python3
"""Find song boundaries in a live multitrack and transcribe the lead vocal, so each song can be named.
Runs on the MAC that holds the audio (needs soundfile, numpy and faster_whisper).

  song_markers.py STEMS_DIR --vocal "LEAD VOX" --band "KICK" --band "SNARE" --band "BASS" ... [--out DIR]

--band takes filename substrings for 6-12 stems that play in every song (kick, snare, hats, bass, keys,
guitar). A song is where >= 2.5 of them sound (5 s smoothing); a gap of a few seconds between runs is a
candidate boundary. Writes to --out (default /tmp/song_markers):
  runs.txt        band-playing runs  (start-end, length, m:ss)
  levels.npy      per-second dB, band stems then vocal (for checking a boundary inside a segue)
  vocal.txt       "m:ss lyric" lines from faster-whisper small
Then: read vocal.txt, name each song (stage talk often names it; the console's snapshot list is the
best name list), pick each start from runs.txt (talk before a song belongs to that song), check
segues in levels.npy, and write markers.csv (time,name). Mark unsure names "? <lyric hook>".
Apply with lt_markers.py while the session is closed.
"""
import argparse, glob, os
import numpy as np
import soundfile as sf

ap = argparse.ArgumentParser()
ap.add_argument("stems"); ap.add_argument("--vocal", required=True)
ap.add_argument("--band", action="append", required=True)
ap.add_argument("--out", default="/tmp/song_markers")
ap.add_argument("--no-whisper", action="store_true")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
files = sorted(f for f in glob.glob(os.path.join(a.stems, "*")) if os.path.splitext(f)[1].lower() in (".wav", ".aif", ".aiff", ".flac"))


def pick(sub):
    m = [f for f in files if sub.lower() in os.path.basename(f).lower()]
    if not m:
        raise SystemExit("no stem matches " + sub)
    return m[0]


def per_sec(path):
    f = sf.SoundFile(path); sr = f.samplerate; out = []
    while True:
        b = f.read(sr, dtype="float32", always_2d=True)
        if len(b) == 0:
            break
        out.append(20 * np.log10(np.sqrt(np.mean(b[:, 0] ** 2)) + 1e-9))
    return np.array(out)


band = [pick(b) for b in a.band]
vocal = pick(a.vocal)
acts = [per_sec(p) for p in band + [vocal]]
m = min(len(x) for x in acts)
A = np.stack([x[:m] for x in acts])
np.save(os.path.join(a.out, "levels.npy"), A)
th = []
for x in A[:len(band)]:
    act = x[x > -70]
    th.append(np.percentile(act, 50) - 12 if len(act) else 0)
on = (A[:len(band)] > np.array(th)[:, None]).sum(0)
playing = np.convolve(on, np.ones(5) / 5, "same") >= 2.5
runs, s = [], None
for i, p in enumerate(playing):
    if p and s is None:
        s = i
    if not p and s is not None:
        runs.append((s, i)); s = None
if s is not None:
    runs.append((s, m))
with open(os.path.join(a.out, "runs.txt"), "w") as o:
    for x, y in runs:
        o.write("%5d-%5d  %4ds   %d:%02d\n" % (x, y, y - x, x // 60, x % 60))
print(open(os.path.join(a.out, "runs.txt")).read())
if not a.no_whisper:
    from faster_whisper import WhisperModel
    wm = WhisperModel("small", device="cpu", compute_type="int8")
    segs, _ = wm.transcribe(vocal, language="en", vad_filter=True, condition_on_previous_text=False)
    with open(os.path.join(a.out, "vocal.txt"), "w") as o:
        for sg in segs:
            o.write("%d:%02d %s\n" % (sg.start // 60, sg.start % 60, sg.text.strip())); o.flush()
print("SONG MARKERS DONE", a.out)
