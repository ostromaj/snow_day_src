# Snow Day (source)

Source for **Snow Day**, a 1-minute storm game for Mr. O's students. The public, playable copy lives in `ostromaj/snow_day` (GitHub Pages).

- You're the storm: drag the cloud, tap Burst, bury the town before the plows and salt trucks clear it.
- Inches decide the call: Open / 2-hour delay / Early dismissal / SCHOOL CLOSED / CLOSED ALL WEEK.
- Upgrade tree (Cloud Power, Weather Tricks, Sabotage + secret nodes), Next Winter rebirth (4 towns).
- Dr. Frost (fictional superintendent) music-video announcements, all original lyrics.
- Shared arcade leaderboard (game id `snowday`, score = inches x 10), plays counter, badges.
- Saves per device in localStorage (`snowday.save`).

To publish: build the public copy (minified script, debug hooks removed) into `snow_day/index.html`.

## Dr. Frost's vocals
`vox/` holds pre-made vocal clips. `voxgen/` makes them with the Kokoro TTS model (kokoro-onnx; model files from huggingface `fastrtc/kokoro-onnx`): rap lines are time-squeezed to fit each bar, choruses are autotuned to the song's chords (praat-parselmouth), ad-libs come from `adlib.py`. If you change lyrics in `songs.json`, change the matching captions in `index.html` and rerun `python3 gen.py am_michael`.
