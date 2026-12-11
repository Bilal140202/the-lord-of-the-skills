---
name: character-consistency
description: Keep one character recognisable across every shot of a video: reference sheet, wardrobe lock, seed strategy and a continuity checklist.
---
# Character consistency

Character consistency is the fastest way to make an AI video look fake: a face, jacket or hair that changes between shots. Fix it before generating, not after.

## Build a reference sheet first

Before any shot, produce one still of the character that you will reuse:

- front, three-quarter and profile at the same light
- the exact wardrobe, including the one detail you will always mention (a red scarf, a chipped tooth, a faded logo)
- neutral expression, then the two expressions the video needs

Save it. Every later prompt refers to it ("same man as the reference, same grey apron") and, where the model supports it, attach it as an image reference.

## Lock what you can

| Lever | How to use it |
|:---|:---|
| Image reference | Attach the reference still to every generation if the tool allows it. |
| Seed | Keep the same seed across a shot's retries so only your prompt changes. |
| Wording | Repeat the identical description phrase, word for word, in every prompt. Vary nothing. |
| Wardrobe | One outfit per scene. Change clothes only on a hard cut, never mid-scene. |
| Lens and light | Same lens and light per location. A character lit differently reads as a different person. |

## Continuity checklist, run before the edit

- [ ] Same hair length and colour in every shot
- [ ] Same wardrobe, same side of the body for bags, straps, phones
- [ ] Same screen direction: if they walk left to right in shot 2, they do not walk right to left in shot 3
- [ ] Same time of day: shadows do not jump from long to short inside one scene
- [ ] Hands and props: count fingers, count objects. Six fingers is a re-render, not a fix in post
- [ ] Age and build consistent with the reference, not with the prompt's mood

## When it still drifts

Do not fix a drifting face by prompting harder. Cut away: use the detail shot (hands, object, over the shoulder) for the beats where the face would fail. Coverage exists for exactly this.

If the whole video needs the character speaking to camera, generate fewer, longer shots. Fewer cuts means fewer chances to drift.
