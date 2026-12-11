---
name: topic-to-script
description: Turn a topic or a one-line idea into a shootable script with a hook, beats, voiceover lines and on-screen text, sized to a real runtime.
---
# Topic to script

Use this when someone gives you a subject ("why invoices leak money", "the tea stall at 5am") and expects a video script, not a blog post.

## Before writing a word

Fill these four in, and say them back to the user if you had to guess:

| Input | Why it decides the script |
|:---|:---|
| Runtime | 30s is one idea, 8 minutes is three acts. Never write before you know. |
| Platform | Vertical short, horizontal explainer, or square feed cut. |
| Audience | What they already believe. A script that argues with the audience dies in the first 3 seconds. |
| Voice | Narrator in first person, second person ("you"), or no narration at all. |

## Structure that survives editing

1. **Hook, 0-3 seconds.** One sentence, one image, no context. If the hook needs the previous sentence, it is not a hook.
2. **Promise, 3-10 seconds.** What the viewer gets by staying. Concrete: "three ways invoices leak money", not "let's talk about finance".
3. **Beats.** One idea per beat. Each beat is 2-4 shots. Write the beat as a single sentence in caps, then the lines under it.
4. **Turn.** At roughly two thirds, something must change: a number that surprises, a reversal, a reveal.
5. **Close.** Restate the promise in one line and stop. Do not summarise the whole video; the viewer just watched it.

## Output contract

Return the script as a table the rest of the pipeline can read:

```
BEAT 1 — THE HOOK (0:00-0:04)
  VO: "Your invoice went out twice. Nobody noticed for a month."
  ON-SCREEN: INVOICE #2041 — SENT TWICE
  SHOTS: 1
```

Rules:
- Every voiceover line is under 12 words. Longer lines get cut in the edit and lose their ending.
- Write numbers as digits, not words, so the caption pass does not spell them out.
- Mark every place a visual must carry the meaning with `[VISUAL]`. If a beat is all narration, the video is a podcast.

## Runtime maths

At a calm narration pace, one line of 10-12 words is about 4 seconds. Budget 5-8 seconds per shot. A 60-second video is 12-15 shots, not 40.

If the script overruns, cut a whole beat. Do not speed up the narration.
