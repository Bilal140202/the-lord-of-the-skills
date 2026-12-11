---
name: quality-gate
description: The review pass before publishing: a rejection checklist for continuity, sync, legibility, loudness and encode, and what to send back rather than ship.
---
# Quality gate

The QC pass. Run this on the finished video file, not on the shots: it exists to stop a video that looked fine while you were making it from going out broken.

## Watch it three times, doing one job each time

1. **Sound off, at 1x.** Does the story read from pictures and captions alone? If not, the captions or the visuals are carrying the wrong half.
2. **Sound on, eyes closed.** Is the narration complete sentences, correctly paced, with no clipped syllables? Any line you have to re-read is a re-record.
3. **At 2x.** Do cuts land on beats, is anything too long, is the hook in the first two seconds? At 2x, dead air is obvious.

## Reject list

Send it back rather than ship it if any of these is true:

- A face or a hand changes between shots in the same scene
- Lip movement does not match the voice for more than a fraction of a second
- A caption card cannot be read in the time it is on screen
- The bed is louder than the narration anywhere
- A shot has visible warping, morphing or a dissolving object
- Text burned into the picture is misspelled or has a watermark from a tool
- The first frame is black, or the first second has no hook
- The file is under 1 Mbps of video bitrate for 1080p, or has no audio stream

## Technical checks, by command

```bash
ffprobe -v error -show_entries format=duration,bit_rate -show_entries stream=codec_type,width,height,r_frame_rate final.mp4
ffmpeg -v error -i final.mp4 -vf blackdetect=d=0.1 -f null -      # black frames
ffmpeg -i final.mp4 -af loudnorm=print_format=json -f null -      # loudness
```

Expected: one video and one audio stream, duration within a second of the plan, integrated loudness near -14 LUFS, no blackdetect output.

## Report, do not just pass

When you hand the video over, state: duration, resolution, loudness, the shot count, and anything you know is weak. "The third shot drifts on the hands, but it is 1.2 seconds" is useful. "Looks good" is not.
