---
name: edit-assembly
description: Assemble shots, audio and captions into a finished file with ffmpeg: trims, concat, overlays, aspect ratios and platform-safe encodes.
---
# Edit assembly

The edit is where a pile of generated shots becomes a video. Do it with a script you can re-run, not by hand in a timeline, so a re-render of one shot costs one command.

## Lay out the project

```
project/
  shots/        s01.mp4, s02.mp4 ...        # exactly the ids from the shot list
  audio/        voice.wav, bed.wav, sfx/
  captions/     captions.ass
  build/        trims.txt, out.mp4
```

Name shots by id. `final_v3_actual.mp4` is how edits get lost.

## Normalise every clip before the cut

Mixed sources have mixed frame rates, colour ranges and audio sample rates. Fix them once, at the front:

```bash
for f in shots/*.mp4; do
  ffmpeg -y -i "$f" -vf "scale=1080:1920:force_original_aspect_ratio=decrease,pad=1080:1920:(ow-iw)/2:(oh-ih)/2,fps=30,format=yuv420p" \
         -c:v libx264 -crf 18 -preset medium -c:a aac -ar 48000 -ac 2 "build/$(basename "$f")"
done
```

`format=yuv420p` prevents the "video plays on my machine, black on theirs" problem. `fps=30` prevents judder on the cut.

## Cut with a concat list, not with filters

```
file 'build/s01.mp4'
file 'build/s02.mp4'
file 'build/s03.mp4'
```

```bash
ffmpeg -y -f concat -safe 0 -i build/list.txt -c copy build/picture.mp4
```

`-c copy` is instant and lossless. Use filters only where a shot needs a real trim or a transition.

## Put the layers together, in this order

1. picture
2. narration (the thing that must be audible)
3. music bed, ducked
4. effects
5. captions, burned last

```bash
ffmpeg -y -i build/picture.mp4 -i audio/mix.wav \
  -vf "subtitles=captions/captions.ass" \
  -c:v libx264 -crf 20 -preset slow -pix_fmt yuv420p \
  -c:a aac -b:a 192k -movflags +faststart \
  build/final.mp4
```

`+faststart` matters: without it the file has to download before it plays.

## Deliverables

| Platform | Frame | Notes |
|:---|:---|:---|
| Shorts / Reels / TikTok | 1080x1920, 30fps | safe margins top 220 px, bottom 320 px |
| Feed square | 1080x1080 | centre the subject; crops both ways |
| YouTube landscape | 1920x1080 | keep the subject inside the middle 80% |

Produce the widest master first, then crop to the others from the master, never re-render from the shots.

## Checks before you call it done

- [ ] Total duration matches the plan within a second
- [ ] No black frame at any cut (`ffmpeg -vf blackdetect`)
- [ ] Audio starts at 0 and does not clip
- [ ] Every shot is the id you meant: watch the whole thing once, at speed, with sound off, then once at normal speed
