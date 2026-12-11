---
name: sound-design-sync
description: Build the music bed and effects against a beat grid, duck the bed under narration, and hit a consistent loudness without clipping, using free tools.
---
# Sound design and sync

A video with correct sound feels professional even when the pictures are ordinary. A video with wrong sound feels broken even when the pictures are beautiful.

## Set the loudness target first

Every platform normalises. Mix to the target, do not mix by ear at 2am:

| Target | Value |
|:---|:---|
| Integrated loudness | -14 LUFS (streaming), -16 LUFS for spoken-word podcasts |
| True peak | -1.0 dBTP, never above -0.1 |
| Narration vs music bed | narration 4-8 dB above the bed |

```bash
# measure
ffmpeg -i mix.wav -af loudnorm=print_format=json -f null -
# apply
ffmpeg -i mix.wav -af loudnorm=I=-14:TP=-1.0:LRA=11 -ar 48000 out.wav
```

## Find the grid before you place anything

Music that is slightly off the cuts is worse than no music. Get the tempo, then place cuts on beats:

```bash
# tempo and beat times, no service needed
python3 -c "import librosa; t,_=librosa.beat.beat_track(y=librosa.load('bed.wav')[0], sr=22050); print(t)"
```

With 120 BPM, a beat is 0.5 s and a bar is 2 s. Plan shot durations in multiples of the beat you actually have. If the track is 96 BPM, a 2.0 s shot will drift; use 1.875 s or 3.75 s.

## Ducking

The bed must step back when someone speaks, and come back when they stop:

```bash
ffmpeg -i bed.wav -i voice.wav -filter_complex \
"[0:a][1:a]sidechaincompress=threshold=0.03:ratio=8:attack=15:release=250[bed];[1:a][bed]amix=inputs=2:duration=first:dropout_transition=0" \
mix.wav
```

Listen at low volume. If you cannot hear the words at low volume, the duck is not deep enough.

## Effects that earn their place

- **Hit points**: one sound on the turn of the video, not on every cut.
- **Room tone**: 1-2 seconds under silence. Digital silence sounds like a mistake.
- **Transitions**: a whoosh on every cut is a tell. Use sound only when the cut is a change of place or time.

## Failure modes to name out loud

- Bed louder than narration: the most common failure, and the one that gets a video muted.
- Clicks at cut points: usually a cut inside a waveform. Add a 10 ms fade at both ends of every clip.
- Music that resolves before the video does: trim the bed to the last beat, then fade 300 ms.
- Loudness matched but dynamics flattened: loudnorm flattens. Apply it last, once.
