# 🐘 Harad — Video & Motion

> *From the southern sands come the great beasts that carry the story.*

Skills for taking a topic or a script all the way to a finished video: script, shot list, generation prompts, character consistency, voice, captions, sound, assembly, review and packaging.

## Why this kingdom exists

The other kingdoms have pieces of this scattered around: writing skills that stop at the script, agent skills that stop at the plan, design skills that stop at the frame. None of them own the part where a script becomes a file you can publish.

Harad is that whole pipeline, written as operating instructions with the failure modes named, because every one of these steps has a way of looking finished while being broken.

## What is in it

| Skill | What it does |
|:---|:---|
| `topic-to-script` | Topic to a shootable script: hook, beats, voiceover lines, runtime budget |
| `script-to-shotlist` | Script to numbered shots with durations, framing and one prompt each |
| `shot-prompt-writer` | Prompts for open-weight image and video models, seven slots, per-family notes |
| `character-consistency` | Reference sheet, wardrobe lock, seed strategy, continuity checklist |
| `voice-direction` | Narration with free TTS or your own recording: pacing, emphasis, takes |
| `caption-timing` | Word-accurate captions with Whisper, styled and burned or sidecarred |
| `sound-design-sync` | Music bed on the beat grid, ducked under narration, at a real loudness target |
| `edit-assembly` | Assemble with ffmpeg from a script: normalise, concat, overlay, encode per platform |
| `quality-gate` | The review pass: what to reject instead of ship, and the commands that prove it |
| `video-packaging` | Cover frame, title, aspect cuts, metadata, and the honesty rules |

## Free tools only

Everything in this kingdom assumes tools you can run without paying: **ffmpeg**, **Whisper**, **Piper** or **edge-tts**, **ComfyUI** with open-weight models (Wan, LTX-Video, HunyuanVideo, CogVideoX, Stable Diffusion, FLUX-schnell), **librosa**, and a free Colab or Kaggle GPU when you need one. If a step needs a paid model to work, the skill says what to do instead rather than assuming you have it.

## Install it

```bash
lotr install --kingdom harad
lotr search "storyboard" --kingdom harad
lotr show "caption timing"
```

Or read any of them in the browser: [bilal140202.github.io/the-lord-of-the-skills](https://bilal140202.github.io/the-lord-of-the-skills/).

## How these were written

As instructions an agent can follow end to end, not as explanations of what video is. Each one states its inputs, its output contract, and the specific ways it fails, because the failures are the part that costs a day.
