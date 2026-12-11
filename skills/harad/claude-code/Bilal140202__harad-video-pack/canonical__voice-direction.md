---
name: voice-direction
description: Direct narration with free text-to-speech (Piper, edge-tts, Kokoro) or your own recording: voice choice, pacing, emphasis, takes and the failure modes of each.
---
# Voice direction

Voiceover and text-to-speech narration: TTS reads punctuation, not intention. You supply intention with structure, not adjectives.

Free tools, all local or free to run: **Piper** (fast, offline, small voices), **Kokoro** (open weights, natural for English), **edge-tts** (free Microsoft voices, needs a connection), **Coqui TTS** (older but flexible), or a phone recording of yourself, which is still the best voice for anything personal.

## Choose the voice against the script

- Does this voice sound like it has done the thing it is describing?
- Is it too clean for a story about a dirty workshop?
- Would it be believable saying the last line, which is the one people remember?

If nothing fits, change the script's voice (first person to second person, or narration to on-screen text) rather than forcing the wrong voice.

## Write for the ear

- One idea per sentence. Split at every comma you cannot hear.
- Mark emphasis with capitals on the one word that carries the meaning: "nobody NOTICED".
- A full stop buys a beat of silence. A comma does not.
- Spell out what must be said a particular way: "two thousand and forty-one", "A-I", "five A-M".
- Numbers, dates and units: write them as you want them spoken in the TTS text. Keep the digits in the script and give the TTS its own copy.

## Takes

Generate one line per call, never the whole script in one go.

```bash
# Piper: one line, one file, deterministic
echo "Nobody NOTICED for a month." | piper --model en_US-lessac-medium.onnx --output_file line_07.wav
# edge-tts: same line, alternate voice, for a second take
edge-tts --voice en-US-AndrewNeural --text "Nobody NOTICED for a month." --write-media line_07_b.wav
```

- A bad line costs one line, not the whole read.
- Keep two takes per line: one calm, one pushed. Choose in the edit.
- Same voice, speed and pitch for every line. Changing speed per line makes the edit sound spliced.

## Failure modes, named

- **Clipped syllables.** Leave 150 ms of silence at both ends of every line, or the first consonant disappears under the music.
- **Emphasis on the wrong word.** TTS often stresses the word before your marker. Rewrite the sentence so the stressed word falls where you want it, or split the sentence.
- **The flat read.** Every voice reads lists flat. Break a list of three into three short sentences.
- **Numbers read as digits.** "2041" becomes "two thousand and forty-one" or "twenty forty-one" depending on the voice. Spell it in the TTS copy.
- **Wrong pronunciation of a name.** Give the TTS a phonetic spelling in its copy only. Keep the real spelling in the script.
- **Pace fight with the shot plan.** If a line runs long, cut words, not speed. Speeding up is audible; cutting is not.

## Before you accept a take

- [ ] No clipped first or last syllable
- [ ] Emphasis on the intended word
- [ ] Names and numbers correct
- [ ] Pace matches the planned shot durations
- [ ] Loudness consistent across takes (see sound-design-sync)
