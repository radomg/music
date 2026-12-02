# Instructions for an AI: how this piece is made (and how to change it safely)

Read this before editing `generate.py` or producing a mix. It records the decisions and the
rules that the composer (Rado) set while the piece was built – see `PROMPTS.md` for the history.

## 1. Workflow

1. Edit `generate.py` (Python 3, **standard library only**), run `python3 generate.py`.
2. **Verify by re-parsing the written MIDI**, never trust the generator (section 4).
3. Rado loads the MIDI into **FL Studio Mobile (Android)**, picks the instruments from FL's own
   library (GM program numbers are ignored), mixes, exports a WAV.
4. Check the export (section 5), then `tools/repair.py` → `tools/dark60s_remix.py` → final mix.
5. Deliver as few files as possible: the MIDI, or the one final WAV – no previews unless asked.
6. Rado has a very sharp ear. When he reports a fault (clash, out-of-tune note, weak part),
   it is real: find it in the data, do not argue it away.

## 2. Musical facts (do not change without being asked)

- 3/4, 90 BPM in the MIDI (tempo meta 666666 µs – 666667 shows as "89" in FL Mobile, which
  truncates). The file opens with a **1/8 pickup bar** for the intro strum (`PRE` in `generate.py`).
  Hook bars are **2/4** (intro, end of B1, end of B2, outro);
  A→A and A→B joins stay in 3/4 (2/4 there "kills the flow"); no extra hook bars between sections.
- Form: Intro hook | A1 A2 | B1 | A3 A4 | B2 | Coda (20 bars) | Riff (2) | Outro hook | End.
- **Bar numbers:** FL Studio Mobile displays a 4/4 grid. When Rado names a bar (and beat), convert
  it from the 4/4 grid to the 3/4 bars (tick = (bar−1)·1920 + beat offset, minus the pickup) and
  confirm what note is there before changing anything – this caused several misunderstandings.
- Intro: Guitar 2 plays **one** aggressive raked C#7 strum (G#2 C#3 G#3 B3 C#4 G#4, no 3rd) that
  starts a 16th before the hook and rings under it. More strums inside the intro were rejected.
- B2 is darker than B1: Guitar 1's strums leave out the top string, Guitar 3 plays bars 42–45 an
  octave lower – louder, pushed ahead and chopped so it still cuts through – and climbs back up
  from bar 46 into the coda.
- A harmony as Rado hears it: **F#m | Amaj9 | F#m | Amaj9 | Gmaj9 | A | Gmaj9 | A** – bars 2/4 are
  rootless Amaj9, bars 5/7 rootless Gmaj9. Never put G or A natural where they rub against the
  F# / G# that are sounding.
- B: Bm Em A7 D Bm F#m G#7 C#7 (B2: Em7, D7, F#7, G#m7b5). C#7 hook leads back to F#m via E#→F#.
- A→B: F#7 on the last 3-and of A (A#2 + E4 over the ringing F#4).
- The ending is **unresolved** (C#7#9) on purpose – Rado likes that it makes you replay the piece.
- Keep: the coda opening (Lágrima-like falling 3rds with an inner E), the hook melody in A3/A4,
  the anticipations in Guitar 2's A riff, the blue notes, the twangy riff before the outro hook.
- Guitar 4 (electric, Gilmour-like): in A it plays **mostly falling** lines, one note at a time –
  A2 in quarters, A3 alternating falls with a lift at each phrase end, A4 sparse half notes under
  Guitar 3's runs. Ornaments: upward vibrato, whole-tone bends, pre-bend releases (sound a tone
  higher, fall to the written note – both notes chord tones). In B: the bass rhythm one octave above
  Guitar 2, kept soft (it sits on Guitar 1's strum); the blue hammer-ons stay an octave higher, since
  a m2 below would grind on Guitar 1's 3rd. In the coda it doubles Guitar 3 in **unison**, like the
  twin guitars of "Nowhere Man" – you should only notice two players when you listen closely: own
  humanising, slightly shorter and much softer notes (about half of Guitar 3's velocity), top note
  only where Guitar 3 plays 3rds, **no pitch bends and no vibrato** (two vibratos or a bend against
  a straight note sound out of tune); where Guitar 3 bends it joins on the target once the bend is up.
  Riff, outro hook and last note: an octave lower (the hook then sounds in three octaves).
- A4 ends with A2's last four bars (all guitars, A2's levels), so A4 → B2 moves from calm to
  sparkle exactly like A2 → B1.
- Guitar 4 enters A1 in its third bar with long falling notes, softer than in A2, never doubling
  Guitar 1's counter melody.
- Coda repetitions are intentional ("Twist and Shout" strength); each repeated phrase ends one
  note higher than its first statement: bar 53 (held 3rd B5/G#5 instead of G#5/E5, last note
  C#6 instead of B5), bar 57 (long note A5 instead of B5 – Guitar 1's top G#4 there becomes E4
  so it doesn't rub) and bar 59 (B4 → E5).
- Things that were tried and rejected: boom-chick strumming in the coda, hooks between A and A
  or A and B, a busy "do-everything" fourth guitar, bass lines without melodic value,
  copying the bass rhythm in the solo guitar in B, 2/4 bars inside the A sections,
  rising sweeps and high notes (G#4–A4) for Guitar 4 in A4 – they fight the solo,
  a fading "valley" for A4's second half (led nowhere), an independent, ever-varying Guitar 4 in the
  coda ("John" – too distracting), Guitar 4 vibrato or bends in unison with Guitar 3 (out of tune).

## 3. MIDI rules (Rado's rules)

- Over a fixed ground, **every note must belong to the chord of the beat it lands on**
  (extensions of that chord are fine; passing tones only if they belong to the beat).
- **Anticipated notes/chords must contain the arriving chord's notes.**
- No minor-2nd / minor-9th rubs between any two tracks (except deliberate blue notes inside one line).
- **Vibrato must be upward-biased** (strings bend sharp, never flat).
- Pitch bends: **whole-tone only**, and FL Studio Mobile renders them unreliably – in fast or
  exposed passages use **hammer-ons** (a 70-tick grace note a tone below, then the target)
  instead. A bend must touch only its own note and return to centre before the next note.
- Triplet passages need a triplet grid for every part.
- Percussion (if ever added) is exempt from minimum-length filters.
- Humanise each guitarist separately (own seed, own timing lag) – they are different players.
- Bars of different length: build in 3/4 bars, then squeeze hook bars to 2/4 and write
  time-signature changes (see `squeeze()`).

## 4. Verification checklist (run after every change)

Parse the written `.mid` (all tracks, all channels) and check:
- per track: no overlapping notes of the same pitch, no hanging notes;
- every pair of tracks: no simultaneous notes a minor 2nd / minor 9th apart (overlap > 40 ticks);
- every note of a changed part belongs to its bar's chord (list exceptions and justify them);
- pitch-bend regions touch exactly one note and end at centre (8192);
- markers, bar count and 2/4 positions are where intended;
- velocities: sections build A1 < A2 < A3 < A4, B2 > B1, the coda rises to the solo.

## 5. Mix check and mastering

Measure the export per section (RMS, peak, L–R balance, 100–700 Hz "body" vs 1.5–6 kHz "top").
Lessons from this piece:
- exports clipped when the 4th guitar was added → master volume ≈ −5 dB in FL;
- unison doubling adds up hard on peaks and hides the acoustics: Guitar 4 stays about half of
  Guitar 3's velocity in the coda and soft in B – then the acoustic strumming comes through;
- the mix leans ~1.1 dB left (Guitar 1) → re-centre (`repair.py ... 1.1`);
- a solo moved an octave lower disappears into the acoustics – compensate with velocity, push
  and shorter notes (or a little 2–3 kHz in FL);
- the solo guitars must not shadow the acoustic rhythm guitars – keep their top band ~1–2 dB down;
- FL exports are boxy (150–500 Hz) and dull above 2 kHz.

Release chain:
```
python3 tools/repair.py export.wav repaired.wav 1.4     # rebuild clipped peaks, headroom, centre
python3 tools/dark60s_remix.py repaired.wav final.wav   # 60s tape version (F minor, ~85 BPM)
```
`dark60s_remix.py`: varispeed one semitone down (resample 89/84 – clean, no artifacts),
subtle wow/flutter, 70 Hz high-pass, +1.5 dB at 220 Hz and 1.2 kHz, −3 dB at 3.8 kHz,
6.5 kHz low-pass, tanh tape saturation, side ×0.55, dark 1.7 s echo-chamber IR + 105 ms slapback,
hiss at −52 dB, gentle 1.6:1 glue, −16.5 dB RMS, limiter at −1 dBFS, TPDF dither.
Target: no clipping, L–R within 0.5 dB, about −17 dB RMS, dynamics kept.
