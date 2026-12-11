---
name: script-to-shotlist
description: Break a finished script into a numbered shot list with durations, framing, camera movement and one generation prompt per shot.
---
# Script to shot list

A storyboard or shot list is the contract between the script and the generation. Every shot gets an id, a duration, a framing and one prompt. Nothing else.

## The table

| id | secs | framing | camera | what happens | prompt |
|:---|:---|:---|:---|:---|:---|
| s01 | 3 | wide | static | street at dawn, no people | `wide static shot, empty market street at dawn, wet stone, low mist, 35mm, no people` |

Rules that keep the edit possible:

- **One action per shot.** Two actions in one generation means one of them will be wrong.
- **Duration in whole seconds, and match the model's native length.** Most video models generate 4, 5 or 8 seconds. Do not plan 3.5; you will stretch it and the motion will smear.
- **Never plan a shot you cannot generate.** If it needs a specific real person, a brand logo, or readable text, plan it as a still, a screen recording, or motion graphics instead.
- **Every shot needs an exit.** The last half second is what the cut lands on. Write it into the prompt: "camera settles", "subject turns away".

## Framing vocabulary

Use these words, not synonyms, so the prompts stay consistent across the whole video:

`extreme wide`, `wide`, `medium`, `medium close`, `close up`, `macro`, `over the shoulder`, `top down`, `low angle`, `dutch`

Camera movement: `static`, `slow push in`, `pull out`, `pan left/right`, `tilt up/down`, `handheld drift`, `orbit`, `crane up`.

Pick one movement per shot. Two movements in one prompt gives you neither.

## Coverage you will regret skipping

For any shot with a person doing something, generate or plan:

1. the wide (where are we),
2. the medium (who is doing it),
3. the detail (hands, object, screen).

Without the detail shot, the edit has nowhere to cut and the video feels like a slideshow.

## Handing off

End the shot list with a count: number of shots, total seconds, number of distinct locations, number of distinct characters. If the total is more than 25% over the target runtime, cut shots now, before generating.
