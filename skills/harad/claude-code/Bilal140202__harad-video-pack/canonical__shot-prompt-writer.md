---
name: shot-prompt-writer
description: Write prompts for open-weight image and video models that specify subject, action, camera, lens, light and end state, with the failure each extra word invites.
---
# Shot prompt writer

A prompt is not a description. It is the set of decisions the model would otherwise make for you: who is in frame, what they are doing, where the camera is, what the light does, and what the frame looks like when it ends.

Everything here assumes free, open-weight tooling: Wan, LTX-Video, HunyuanVideo, CogVideoX or Mochi for motion, Stable Diffusion or FLUX-schnell for stills, driven from ComfyUI on your own GPU or a free Colab/Kaggle session. Nothing in this skill needs a paid API.

## The seven slots

Fill all seven, in this order. Drop a slot only when the shot genuinely has no such thing.

1. **Shot type and camera**: `medium close, static, eye level`
2. **Subject**: who or what, with the two details that identify them (`man in his 50s, grey moustache, oil-stained apron`)
3. **Action, in the progressive**: `wiping a steel counter`, not "wipes"
4. **Setting**: place, time of day, weather (`roadside tea stall, 5am, cold blue light`)
5. **Light**: `single bare bulb overhead, warm pool, rest of frame in shadow`
6. **Lens and texture**: `50mm, shallow depth of field, fine grain`
7. **End state**: what the frame looks like as it finishes (`camera settles, steam crosses the lens`)

## Model family notes

| Family | Prompt length that works | What it is sensitive to |
|:---|:---|:---|
| Wan (2.x) | one action sentence plus one camera sentence | motion verbs, camera language; long prose makes it wander |
| LTX-Video | short, terse | speed and length; it distorts on complex scenes, so keep one subject |
| HunyuanVideo | medium prose | subject detail and lighting; it holds a face well when described precisely |
| CogVideoX | medium | motion magnitude; ask for "slow" when it invents movement |
| SD / FLUX (stills) | comma-separated clauses | aspect direction in words ("vertical composition"), `no text` |

Whatever the family: one action, one camera move. Two of either gives you neither.

## Words that quietly break a shot

- **"Cinematic" alone.** It means nothing. Say what makes it cinematic: `anamorphic flare, teal shadows, warm skin`.
- **"Dynamic", "epic", "4K".** They add no information and pull the model toward generic stock footage.
- **Text you need readable.** Diffusion models invent lettering. Add type in the edit.
- **Two contradictory lights** (`golden hour, neon night`). The model picks one at random per frame, and the shot flickers.
- **Real named people, brands, logos.** Refused, or wrong. Do not plan a shot around them.

## Working method

1. Write the prompt.
2. Generate one, at the model's native length (4, 5 or 8 seconds). Do not plan 3.5 seconds.
3. Look at the failure, not the success: what did the model add that you did not ask for? Remove the word that invited it.
4. Keep a prompt log: shot id, prompt, seed, model, resolution. A re-render should be a copy, not a guess.

## Output

Return prompts in a copy-paste block, one per shot, shot id above each. Never return a paragraph of explanation where a prompt belongs.
