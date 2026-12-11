---
name: caption-timing
description: Produce word-accurate captions with Whisper and burn or sidecar them with ffmpeg, at readable speed, inside the platform safe area.
---
# Caption timing

Captions are read, not watched. If the viewer cannot finish a caption before it disappears, they stop watching the video.

## Get the timings

Free path, no service:

```bash
# word-level timings (Whisper, local)
whisper --model small --word_timestamps True --output_format srt voice.wav
```

Whisper gives sentence-level segments by default; `--word_timestamps` gives you the words, which is what you need for one- and two-word captions.

If you have no GPU, `--model base` is enough for English speech that was cleanly recorded. Feed it the same audio you mixed, not the raw take with music under it.

## Segment for reading

- **One line, one idea.** Break at punctuation, not at a fixed character count.
- **Max two lines, max 32 characters per line** for vertical video; 42 for horizontal.
- **Reading speed**: 12-17 characters per second. Above 20, people stop reading. Below 8, the caption feels stuck.
- **Minimum 1 second on screen**, even for "No."
- Never split a number, a name, or a two-word phrase across cards.

## Style without a design tool

Use ASS subtitles so styling lives in a file you can diff:

```
[Script Info]
PlayResX: 1080
PlayResY: 1920

[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BorderStyle,Outline,Shadow,Alignment,MarginV
Style: Base,DejaVu Sans,64,&H00FFFFFF,&H00000000,1,4,0,2,180
```

`Alignment 2` with `MarginV 180` keeps text clear of the platform's own UI. That margin is the single most common mistake: captions that sit under the like button.

## Burn or sidecar

- **Burn** (`-vf subtitles=captions.ass`) when the video is going to a platform that may not render sidecar files.
- **Sidecar** (`.srt`) when the platform does its own caption rendering, or when you need the text for accessibility and translation.
- Deliver both when you can. Sidecar costs nothing and helps search.

## Checks

- [ ] Every caption card readable at 1x without pausing
- [ ] No card over 2 lines, nothing clipped at the frame edge
- [ ] Names, numbers and jargon spelled as spoken
- [ ] Captions match the audio after any cut; re-run timings if you trim the video
- [ ] Safe area respected on all three aspect ratios you are delivering
