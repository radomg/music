# Friday Afternoon – Tear and Smile

*Dedicated to my dear friend Nikolay Mladenov, who played Tárrega's "Lágrima" for me for the
first time and planted in me a love for the classical guitar.*

An instrumental piece for four guitars by **Rado** (November 2026) – a small variation on
the tear. **"Lágrima" ("teardrop") by Francisco Tárrega is its main inspiration**: the piece has
its own melody and harmony, but carries Lágrima's spirit – sighing, falling lines under the
picked theme, a falling figure in thirds that opens the coda, and the journey from
gentle melancholy to a more dramatic, searching mood. The *smile* is the 60s side:
fingerpicking, blue notes, twangy country-waltz licks. It ends on an unresolved chord.

![cover](friday_afternoon_tear_and_smile_cover.jpg)

## Files

| File | What it is |
|---|---|
| `friday_afternoon_tear_and_smile.flac` | **the final mix** (released 60s version, lossless) |
| `friday_afternoon_tear_and_smile.mid` | the arrangement – 4 guitar tracks |
| `generate.py` | regenerates the MIDI, Python 3 standard library only: `python3 generate.py` |
| `friday_afternoon_tear_and_smile_cover.jpg` | cover, 3000×3000 |
| `tools/repair.py` | prepares an FL Studio export: rebuilds clipped peaks, headroom, re-centres |
| `tools/dark60s_remix.py` | the released sound: tape varispeed −1 semitone, dark tone, saturation, echo chamber, loudness |
| `tools/master.py` | alternative plain master (original key, brighter) |
| `AI_INSTRUCTIONS.md` | how an AI can rebuild, check, change and mix this piece |
| `PROMPTS.md` | transcript of the prompts the piece was built from |

Final mix from an FL Studio Mobile export (tools need numpy + scipy):

```
python3 tools/repair.py export.wav repaired.wav 1.1
python3 tools/dark60s_remix.py repaired.wav final.wav
```

## The music

- **Meter / tempo:** 3/4 at 90 BPM; hook bars in 2/4; the MIDI opens with an 8th-note pickup (the intro strum). Released version: tape slowed one semitone → F minor, ~85 BPM.
- **A (picked):** F#m | Amaj9 | F#m | Amaj9 | Gmaj9 | A | Gmaj9 | A – Rado's figure: root, dip, root, long note on 2-and, pickup on 3-and.
- **B (strummed):** Bm | Em | A7 | D | Bm | F#m | G#7 | C#7-hook (B2: Em7, D7, F#7, G#m7b5).
- **C#7 hook (2/4):** C# G# C# B(long) E→E# → F# – the blue E hammered onto E#.
- **A → B:** F#7 on the last 3-and of A (A#2 + E4 over F#4).

### Structure (73 bars)

| Bars | Section | Guitar 1 (acoustic) | Guitar 2 (low strings) | Guitar 3 (solo, soft Strat) | Guitar 4 (electric) |
|---|---|---|---|---|---|
| pickup + 1 | Intro hook (2/4) | C#7 hook | one aggressive raked C#7 strum (no 3rd), just before the hook | hook, octave up | – |
| 2–9 | A1 | arpeggio + counter melody | singing riff, anticipations | doubles G1 an octave up, a hair ahead | enters in bar 4: long falling notes |
| 10–17 | A2 | strum-on-1 + arpeggio, then counter | riff | rising figure, high falling figure | falling quarter-note lines, release "sighs", vibrato at phrase ends |
| 18–25 | B1 | boom-chick + damped strums, C#7 hook | driving 8ths + 16th runs | melodic solo, bends, blue notes | bass rhythm an octave above G2, blue hammer-ons up high |
| 26–33 | A3 | arpeggio + high double stops + counter | riff + ornaments | the hook melody | falling lines, a lift at each phrase end, bend + releases |
| 34–41 | A4 | strum-on-1 + arpeggio; bars 38–41 = A2's ending | riff | 16th-run hook (34–37), then A2's falling figure | falling half notes, then A2's ending |
| 42–49 | B2 (darker) | as B1 (Em7, D7, F#7, G#m7b5), top string left out | faster drive | solo starts an octave lower, dug in and pushed (42–45), back up from 46 | bass rhythm an octave above G2 |
| 50–69 | Coda (F#m \| Amaj9 ×10) | dreamy → strum → rushing 16ths → hard strums | riff → ever harder drive | Lágrima-like falling 3rds, hook ×2 (repeats vary: bar 53 held 3rd and last note go up, bar 57 long note falls to A5, bar 59 ends up), climbing solo | doubles the solo in unison, softly, top notes only, no bends |
| 70–71 | Riff | F#m strum, C#7 on 1 and 2-and | drive | twangy country-waltz riff | the riff, octave lower |
| 72 | Outro hook (2/4) | C#7 hook, hard | hook drive | hook two octaves up | hook, octave lower (three octaves with G1 and G3) |
| 73 | End | C#7#9, left unresolved | C# | C#6 with vibrato | C#5 with its own vibrato |

FL Studio Mobile notes: the MIDI holds time-signature changes (2/4 bars) and whole-tone pitch
bends on Guitar 3 (B1, A parts, coda) and on Guitar 4 (A parts, last note) – set both pitch-bend
ranges to ±2 semitones. Mix that worked: master ≈ −5 dB, Guitar 1 near centre,
Guitar 1 slightly left, Guitar 2 slightly right, Guitar 3 left, Guitar 4 right (1–2 o'clock),
solo guitars kept under the acoustics. FL Studio Mobile shows bar numbers on a 4/4 grid, so its
bar numbers differ from the 3/4 bars in this table.

## Credits & license

Music written and arranged by Rado; the arrangement was developed in conversation with
Claude (Anthropic) – see `PROMPTS.md`. Produced in FL Studio Mobile. Inspired by
Francisco Tárrega's "Lágrima" (public domain).

Licensed under CC BY-SA 4.0.
