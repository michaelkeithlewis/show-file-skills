# Show records on Samply: interleave, stack, markers

How a multitrack show or rehearsal recording becomes one Samply link the band and crew can scrub: a stereo mix per print feed, the mixes stacked as versions of one track, and a timed comment over every song. Proven on a run of festival and theatre shows recorded in LiveTrax (Ardour-based) off a DiGiCo, and on rehearsal days from the same rig.

## The shape we deliver

- **Shows:** ONE track for the whole show. No per-song splits. Each song is a range comment on the track ("3. Song Title", start to end), so a listener clicks a comment and lands on that song.
- **Rehearsals:** one track per song, cut out of each take by loudness (see "Rehearsal splits"). A day's takes go in one project named for the day.
- **Two mixes, one track:** when more than one print feed was recorded (for example a dry console mix and a socials/broadcast mix), upload both and stack them as versions of the same track, the one people should hear first on top. The comments and the link stay on one track, and the version switcher flips between mixes at the same playhead.
- **Format:** 48 kHz 24-bit WAV. Not FLAC, not MP3. Samply plays the WAV fine and people download what they hear.

## 1. Interleave the print feeds

Multitrack recorders write each input as its own mono file, so a stereo print feed arrives as two files (`..._63 SOCIALS L-1.flac`, `..._64 SOCIALS R-1.flac`). Join them into one stereo file and resample in the same pass:

```
RATE=48000 scripts/interleave_lr.sh "Take1_63_SOCIALS L-1.flac" "Take1_64_SOCIALS R-1.flac" "Socials Mix.wav"
RATE=48000 scripts/interleave_lr.sh "Take1_61_DRY REC L-1.flac" "Take1_62_DRY REC R-1.flac" "Dry Mix.wav"
```

- First file is LEFT. Check the channel names before you join; a swapped pair sounds fine on most material and nobody notices until the panned guitar is on the wrong side.
- `RATE` resamples with soxr. Leave it unset to keep the source rate (shows recorded at 96 kHz are twice the upload for no audible gain).
- If the recorder is on a road network, pull only the print-feed files and the session file, not the whole multitrack. With a slow venue uplink, transcode on the recorder first (a high-bitrate stereo Opus is about a tenth of the FLAC pair) and decode to 24-bit WAV on the receiving machine.

## 2. Upload and stack the mixes

1. Make the project (`POST /projects`), one per show or per rehearsal day, named for the artist, venue or day and date.
2. Upload the BOTTOM mix first, then the top mix, each as its own stack (`samply_cli.py upload`). Note each upload's `stackid` and `boxid` (the version box).
3. Stack the top mix onto the bottom one and label both versions: `scripts/show_stack.js <projectId> <bottomStackId> <bottomBoxId> <topBoxId> "Dry Mix" "Socials Mix"`.
4. Rename the stack to the show name with the API rename (`samply_cli.py rename`, the stack id). The stack shows its newest version's name, so do this last.

Why the web store and not the API: `upload --version-of` adds a NEW upload as a version, but you cannot move an existing stack under another one through the public API. Uploading the second mix straight onto the first with `--version-of` works too if you only need two versions and do not need version labels; `show_stack.js` is for labels and for stacking files that are already up.

Wait about 30 seconds after the uploads before stacking: the web app has to see both boxes first. The script waits up to a minute and fails loudly if the stack did not land.

## 3. Markers: one range comment per song

Samply comments carry a start and end time, which is what makes them work as song markers. The public API has no comment endpoint, so `scripts/show_markers.js` writes them through the web app's comment store:

```
SAMPLY_CDP=http://127.0.0.1:9222 node scripts/show_markers.js <projectId> <stackId> <boxId> notes.json
```

`notes.json` is `[[start_s, end_s, "1. Song Title"], ...]` in seconds from the start of the file. `boxId` is the version the comments hang on: put them on the version that sits on top. The script skips any comment whose text already exists, so it is safe to run again after fixing a few names.

Number the comments ("1. ", "2. "). Mark a name you are not sure of with "?" and a clue ("2. ? (opener, 'turn the radio down')") rather than guessing, and fix it when the band tells you.

### Where the song times come from

Use the first one that exists:

1. **Snapshot markers in the recording session.** If the engineer fires console snapshots (scenes) and the recorder writes them as markers, those are the best names. `scripts/session_markers.py` reads them out of an Ardour or LiveTrax session file and converts them to file time (see below).
2. **Loudness.** `scripts/song_regions.py` finds the songs as loud stretches (below). Good for times, says nothing about names.
3. **The lead vocal.** Transcribe the lead vocal input over each song window (Whisper or similar) and match a line to the set list. Slower, but it names songs the snapshot list does not.
4. **A reference.** Cross-correlate against an earlier, already-named recording of the same set. Check that reference's labels first; ours had two songs swapped.

### Snapshot markers in an Ardour / LiveTrax session

```
python3 scripts/session_markers.py "Show.ardour" "Take1_63_SOCIALS L-1" 3364.9 --map names.json > marks.json
```

Arguments: the session file, the base name of the take's audio file (without extension), and that file's duration in seconds (`ffprobe`). Output is `[[time_s, "Song Title", "RAW SNAPSHOT NAME"], ...]`.

- Markers only reach the session file when the session is saved. Read it after the take stops (or after a save), not during.
- Ardour stores positions as `a<ticks>` in "superclock" units. The tick rate is not written next to them and changed between versions (282240000, 508032000 and 56448000 per second all occur). The script picks the rate that makes the take's region length match the real file duration.
- Marker times are session time. The take's playlist region gives where the file starts in the session (`position`) and how far into the file it starts (`start`); file time = marker - position + start.
- `--map` is a JSON object of snapshot name to song title. Snapshot names are console shorthand ("#BIG MIKE", "YAMAHA 20 MS PRED"); utility scenes (TALK, LINECHECK) map to `null` and are dropped, and sub-scenes ("SONG DROP", "SONG OUTRO") map to their parent song. Unmapped names fall back to a fuzzy match at 0.8 similarity, else they are dropped.

Engineers fire snapshots during songs, not only before them, so do not assume a marker starts its song. Name each song window by the snapshot fired most often between the end of the previous song and the end of this one; on a tie, take the last one fired before the music starts. A marker from before the previous song ended never names the next song.

## Rehearsal splits

```
python3 scripts/song_regions.py "Socials Mix.wav" > songs.json
```

Prints `[[start_s, end_s], ...]`. The threshold follows the take, because rehearsal levels move all day: loudness is RMS over 5 s windows, the "band level" is the 95th percentile of those, and music is anything louder than band level minus 9 dB (clamped to -45 to -18 dBFS). Stretches closer than 12 s merge, stretches under 45 s are ignored (count-ins, a riff while tuning), and each kept stretch widens out by up to 60 s into quieter edges (8.5 dB under the threshold) so a soft intro or ending is not cut off. Two widened stretches that touch become one song. Then pad 20 s each side when you cut, and drop anything under 60 s.

No click needed. Talk between songs sits well under the threshold on a print feed. Do not use it to mark a show: songs that segue or run under a speech merge into one region (a 56-minute festival set came back as 7 regions for 11 songs). Shows get their times from snapshot markers or the vocal.

## Gotchas

- A 200 on the upload does not prove the file processed. Open the track in the web app and see a duration before you send the link (`SKILL.md`, "Verify").
- Uploading the same name twice makes a duplicate track, not a version. When a re-run re-uploads, trash the duplicate.
- The web-store calls (`show_stack.js`, `show_markers.js`, `player.js`) use Samply's internal app store and can break when Samply ships. The REST calls are the stable part.
- Keep the multitrack on the recorder until the Samply link is checked. Archive after.

## Session notes

*Add a dated line here after every session: `YYYY-MM-DD, recorder/version, what you found.`*

- 2026-12-11, LiveTrax 3 on macOS off a DiGiCo, 96 kHz: full-show stacks (dry + socials) with 11 to 21 range comments per show, snapshot markers at superclock 282240000/s, take starting at session 0.
