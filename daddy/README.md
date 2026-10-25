# Daddy

*To my dad – Marin Gankov*

A song by Rado for his father, who passed away in 2023. It grew from Rado's own April 2023 guitar recordings
into a band arrangement: 84 BPM, about 2:46.

| File | What it is |
|---|---|
| `audio/daddy_final.flac` | The release mix (lossless) |
| `audio/daddy_2023_original_v3.flac` | Rado's original 2023 solo-guitar recording (source of the riff and the B texture) |
| `midi/daddy_arrangement_27.mid` | Final MIDI, matching the release mix (levels written as velocities) |
| `midi/daddy_arrangement_26.mid` | Same music with all tracks at equal level (the FL Studio Mobile project version) |
| `midi/daddy_arrangement_24.mid` | Version before the B2 variation |
| `midi/daddy_base.mid` | Frozen base: two rhythm guitars (the second is Rado's own v1 take) and a lead from the top strings |
| `midi/source_transcription_*.mid` | Raw Mirelo Studio transcriptions of the 2023 recordings |
| `art/daddy_cover.jpg` | Cover, 3000×3000 |

## Form (MIDI beats, 84 BPM)

| Section | Beats | Meter | Chords |
|---|---|---|---|
| Intro | 0–3 | 3/4 | A7 lick, then D7 (C+F#) |
| A1 | 3–35 | 4/4 | G, D/F#, Em, A7, G, D/F#, Em, A7 |
| B1 | 35–63 | 4/4 | Dm, F, C, A7, Dm, F, C |
| Transition 1 | 63–66 | 3/4 | as the intro |
| A2 | 66–98 | 4/4 | as A1 |
| B2 | 98–126 | 4/4 | Dm, Dm/C#, C, A7, Dm, Dm/C#, C |
| Transition 2 | 126–129 | 3/4 | as the intro |
| A3 | 129–161 | 4/4 | as A1 |
| Coda | 161–225 | 4/4 | 4 × Dm, Dm(maj7)/C#, Dm7/C, G |
| End | 225–229 | 4/4 | Dm |

In the release audio the intro and both transitions are Rado's recorded 4/4 A7 bar, so the audio is 3 beats longer.

## Tracks (FL Studio Mobile instruments)

| Track | Role |
|---|---|
| Classical Acoustic | Main rhythm guitar; the B rhythm figure after the repeated notes |
| Electric Piano Bright | "Your Song" style piano; in the release only in the coda |
| Distortion Feedback | Lead until the coda: top strings of the rhythm, double stops, a third above in A2/A3, the B repeated-note accents, slides |
| Strat Soft 2 | Same lead, clean: the Clapton-style coda solo |
| Strat Mute 2 | Palm-muted drone on open A, repeated D+F double stops of B kept, blues riffs every other bar |
| Hofner Pick | Melodic bass, every chord change pushed an eighth early; walks D, C#, C, B in the coda |
| Drumaxx Dance B | Backbeat with pushes and tom runs; thins out in the coda |

Mixer used for the stems: master about half way; Classical Acoustic, piano and Strat Mute 2 at full; the leads just under;
Hofner Pick and Drumaxx about 85–90%; pans centred. Keep the Pitch Wheel / MIDI CC tracks FL creates on the lead
channels: they carry the slides (bend range ±2 semitones).

## Rebuilding

Python 3 with numpy and scipy; ffmpeg with rubberband for the audio steps. Run from this folder.

1. MIDI: `python3 tools/arrange27.py` → `midi/daddy_arrangement_27.mid` (from `midi/daddy_base.mid`).
2. In FL Studio Mobile: load the MIDI, set the instruments and faders above, export WAV with High quality,
   Split mixer tracks on, Normalize level off, Enable master FX off. (24-bit FLAC stems clip.)
3. Mix the stems: `python3 tools/mix_stems.py <stems folder> sum.wav single`
   (repairs clipped peaks, per-stem EQ, lead hand-over to the clean Strat at the coda, piano only in the coda;
   with arrangement 27 the levels are already in the velocities, so set the extra gains in the script to 0).
4. B texture: `python3 tools/blend_parts.py sum.wav <original.wav> data/daddy_bars.json tex.wav 15t 9:15@35 9:9@98 11:13@106 15:15@122`
5. Riff: cut the original from 0 to 4.3 s, `rubberband=tempo=1.0269`, resample to 48 kHz → `intro_long.wav`, then
   `python3 tools/splice_intro5.py tex.wav intro_long.wav x x spliced.wav`
6. Warm master: `python3 tools/remix_warm.py spliced.wav daddy_final.wav` (−14 LUFS).

`base/build_base.py` rebuilt the frozen base from the cleaned transcription (`base/source_*.mid`; copy them to
`midi/daddy_final.mid` and `mirelo/v1.mid` first).

## Notes

- Nothing in the 2023 playing was treated as a mistake: syncopations, repeated notes and the intro were kept.
- Bends in FL Studio Mobile work when simple: whole tones (or a short semitone then a struck note), started a moment
  after the note, never against another instrument playing the same notes straight.
- Rado's free-timed playing under the quantised MIDI flams on speakers; it works alone (the riff) or as a blurred
  texture far under the band.
