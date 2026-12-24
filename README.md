# Task 3: Motion design over the avatar voiceover

**Deliverables:** `out/banks_16x9_1080p.mp4` (1920×1080) and `out/banks_9x16_1080p.mp4` (1080×1920). Both are 76.1 s, the same length as the source, with the original avatar and voiceover left as they were.

## What's in it
- **Synced graphics.** There are 10 beats. Each element is keyed to the spoken word it supports. "2.8%" counts up on *around 2.8%*, the NPA line draws on *10-year low*, and the home, car and business icons pop in on *homes*, *cars* and *businesses*. Each bank chip appears as its name is said. Loans ↑ vs Savings ↓ comes in on *fewer people*, and the margin bar squeezes on *pressure*. "Cleaning up → Earning big" lands on *earning*.
- **Captions.** These are word-level karaoke subtitles from Whisper timestamps, in groups of 3–4 words. Key words are highlighted.
- **One style.** It's Uber-like: a pure black ground, white type in Inter 400/700/900 and flat #1A1A1A surfaces. Colour carries the story's three chapters: green for the comeback, yellow for the twist and blue for the verdict.
- **Pacing.** The avatar punches in slowly (1.0↔1.06) at every beat change. A progress bar shows where you are in the story.
- **Sound.** There's a music bed built from Apple Loops (Chillwave chords + clap beat, ducked under the voice), whooshes at chapter changes and soft ticks when items land.

## Workflow (template: the next video takes minutes)
1. `whisper source/audio16k.wav --model small --word_timestamps True --output_format json` gives word timings.
2. `beats.json` is the only hand-written file. It says what appears, keyed by the spoken word (`"at": "homes"`). There are no hard-coded times.
3. `python3 gen.py land` / `python3 gen.py port` turns it into a HyperFrames composition in `hf/` or `hf-port/`.
4. `cd hf && npx hyperframes render -q delivery --fps 25 -o ../out/x.mp4` renders the file in about 80 s on this Mac.

For a new video, swap `hf/assets/avatar.mp4`, re-run Whisper, write a new `beats.json` and render. The same beat sheet drives both aspect ratios.
