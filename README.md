<<<<<<< HEAD
# Task 3: Motion Design over an AI Avatar Voiceover
=======
]# Task 3: Motion Design over an AI Avatar Voiceover
>>>>>>> eda7834 (Final)
---
## Description
Turns a plain talking-head avatar video into a finished **motion-graphics video** using **Python**, **Whisper** and **HyperFrames**. Every graphic and caption is timed to the **spoken word** it supports, so the visuals land exactly when the presenter says them.

Covers the full workflow: **speech-to-text timestamps, a JSON beat sheet, code-generated HTML/GSAP composition, captions, sound design, and rendering to both 16:9 and 9:16 at 1080p.**

![Demo](images/demo.gif)

---
## Demo Videos
Click a preview to watch the full video (76.1 s each, original avatar and voiceover unchanged).

| 16:9 (1920×1080) | 9:16 (1080×1920) |
|:---:|:---:|
| [![16:9 video](images/preview-16x9.jpg)](out/banks_16x9_1080p.mp4) | [![9:16 video](images/preview-9x16.jpg)](out/banks_9x16_1080p.mp4) |
| [`banks_16x9_1080p.mp4`](out/banks_16x9_1080p.mp4) | [`banks_9x16_1080p.mp4`](out/banks_9x16_1080p.mp4) |

Smaller previews (about 7 MB each): [`16:9`](out/preview/banks_16x9_1080p_preview.mp4) · [`9:16`](out/preview/banks_9x16_1080p_preview.mp4)

---
## Input
- Source video: `source/avatar.mp4` (1080×1080, 25 fps, 76.1 s)
- Audio for transcription: `source/audio16k.wav` (16 kHz)
- Word timings: `source/audio16k.json` (205 words, from Whisper `small`)
- Storyboard: `beats.json` (10 beats)
- Topic: India's banks, from the bad-loan cleanup to the new deposit war

---
## Features
- **Synced graphics.** Each element is keyed to the spoken word it supports:
  - "2.8%" counts up on *around 2.8%*
  - the NPA line draws on *10-year low*
  - home, car and business icons pop in on *homes*, *cars* and *businesses*
  - each bank chip appears as its name is said
  - Loans ↑ vs Savings ↓ comes in on *fewer people*
  - the margin bar squeezes on *pressure*
  - "Cleaning up → Earning big" lands on *earning*
- **Captions.** Word-level karaoke subtitles from Whisper timestamps, in groups of 3–4 words, with key words highlighted.
- **One style.** Uber-like: pure black ground, white type in Inter 400/700/900 and flat `#1A1A1A` surfaces.
  - Green = the comeback
  - Yellow = the twist
  - Blue = the verdict
- **Pacing.** The avatar punches in slowly (1.0 ↔ 1.06) at every beat change, and a progress bar shows where you are in the story.
- **Sound.** A music bed built from Apple Loops (Chillwave chords + clap beat), whooshes at chapter changes and soft ticks when items land.
- **One storyboard, two layouts.** The same `beats.json` drives both the landscape and the vertical video.

---
## Tech Stack
- **Languages:** Python, HTML, CSS, JavaScript, SVG, JSON
- **Speech-to-text:** OpenAI Whisper (`small` model)
- **Animation:** GSAP 3.15
- **Rendering:** HyperFrames 0.10.58, Node.js, FFmpeg
- **Font:** Inter

---
## Project Structure
```text
task3-motion-video/
│
├── gen.py                  # builds the HyperFrames composition from beats.json
├── beats.json              # the storyboard (only hand-written content file)
├── README.md
├── source/
│   ├── avatar.mp4
│   ├── audio16k.wav
│   └── audio16k.json       # Whisper word timestamps
├── hf/                     # generated 16:9 project
│   ├── index.html
│   └── assets/             # avatar, music, whoosh, tick
├── hf-port/                # generated 9:16 project
├── out/
│   ├── banks_16x9_1080p.mp4
│   ├── banks_9x16_1080p.mp4
│   └── preview/
└── images/                 # README thumbnails and demo GIF
```

---
## Pipeline
1. Extract the audio and run Whisper to get a timestamp for every spoken word
2. Write `beats.json`: what appears in each beat, keyed by a spoken word (`"at": "homes"`)
3. `gen.py` glues split tokens back together (`10-year`, `2.8%`) and looks up the start time of each trigger word
4. It schedules every element on a GSAP timeline (fade, slide, count-up, line draw, bar squeeze)
5. It builds 3–4 word caption groups that brighten word by word
6. It adds the avatar punch-in, progress bar, music, whooshes and ticks
7. It writes one `index.html` for the chosen layout (`land` or `port`)
8. HyperFrames plays the page frame by frame at 25 fps
9. FFmpeg encodes the frames and mixed audio into an H.264 + AAC MP4

---
## Results

| Output | Resolution | Length | Size | Render time |
|--------|-----------|--------|------|-------------|
| `banks_16x9_1080p.mp4` | 1920×1080 | 76.1 s | 39.6 MB | 1m 33s |
| `banks_9x16_1080p.mp4` | 1080×1920 | 76.1 s | 39.8 MB | 1m 48s |

- 10 beats, 64 caption groups
- Both videos match the source length, with the original avatar and voiceover left as they were

---
## Getting Started

### 1. Install the tools
```bash
# Python 3, Node.js (LTS) and FFmpeg are required
pip install openai-whisper   # only needed to re-run transcription
```

### 2. Get word timings (skip if `source/audio16k.json` exists)
```bash
whisper source/audio16k.wav --model small --word_timestamps True --output_format json
```

### 3. Generate the composition
```bash
python3 gen.py land    # 16:9 -> hf/
python3 gen.py port    # 9:16 -> hf-port/
```
On Windows use `py -X utf8 gen.py land`.

### 4. Render
```bash
cd hf
npx hyperframes render -q delivery --fps 25 -o ../out/x.mp4
```
For the vertical video, use `cd hf-port` instead.

---
## Using it for a new video
1. Replace `assets/avatar.mp4` in **both** `hf/` and `hf-port/`
2. Re-run Whisper
3. Write a new `beats.json`
4. In `gen.py`, update `DUR` (video length), the `EMPH` highlight words and the brand text
5. Generate and render

---
## Future Improvements
- Move `DUR`, highlight words and brand text out of `gen.py` into a config file
- Add chart axes and a data source label
- Automatic beat suggestions from the transcript with an LLM
- Auto-generated music ducking under the voice
- One command to run transcription, generation and both renders

---
## Learning Outcomes
- Word-level audio-to-visual synchronisation
- Data-driven (not hard-coded) motion design
- Code-generated video compositions with HTML and GSAP
- Designing one storyboard for multiple aspect ratios
- Layered sound design: music, whooshes and ticks
<<<<<<< HEAD
- Building a reusable template for repeat video production
=======
- Building a reusable template for repeat video production
>>>>>>> eda7834 (Final)
