# Friday Night – Tear and Smile

*A band version of "Friday Afternoon – Tear and Smile" by RADO (December 2026).*

The same Friday afternoon, a few hours later. The solo guitar piece grows into
a full band: the original arpeggio progression on piano, strings carrying the
melody, an electric guitar that shadows it and answers it, and a driving bass
and drums. It stays in 3/4 throughout, a waltz with a backbeat.

## SoundCloud description

> Friday Night – Tear and Smile
>
> The same Friday afternoon, a few hours later.
> My solo guitar piece "Friday Afternoon – Tear and Smile", grown into a band:
> my arpeggios on piano, strings singing the melody, a guitar answering them,
> and a bass and drums that won't sit still, all in 3/4.
> A tear and a smile, now with the lights on.
>
> Also available: a 60s version, slowed down a semitone to F minor, like an old tape.
>
> Music: RADO · Arranged with Claude · Produced in FL Studio Mobile

Tags: waltz, 3/4, indie, instrumental, strings, guitar, piano, Friday

## Arrangement

| Section | What happens |
|---|---|
| Intro / A1 | Piano progression, melody and Guitar 4; bass and kick join halfway through A1 |
| A2 – A4 | Full band: driving bass, backbeat drums, pushes on beat 3-and |
| B1 / B2 | Call and response: strings call, Guitar 4 answers; punchy Rhodes stabs |
| Before B2 | The drop: the last bar of A4 empties out, a hi-hat roll builds into B2 |
| Coda | Guitar 4 doubles the melody; Rado's original 4-guitar recording fades in and takes over the ending |

## Tracks in the MIDI

1. **Piano (main progression):** the original Guitar 1 part, note for note
2. **Lead (melody):** played on strings in the released mix
3. **Guitar 4 (electric):** melody double, plus the B-section answers
4. **Bass:** a driving one-bar figure built from the main riff's shape, with anticipations
5. **Rhodes stabs:** only in B and the first 16 bars of the coda
6. **Drums:** 3/4 with a backbeat, fills, crashes, and the drop before B2

Tempo 90 BPM, F♯ minor (the 60s version is in F minor).

## The coda blend

In both released versions, the coda is not only the MIDI band. Rado's own
4-guitar recording ("Friday Afternoon – Tear and Smile", v7), which lines up
with the band version to the millisecond, fades in from the first bar of the
coda and leads the riff and the ending, so the song ends the way the guitar
versions do: building, played by Rado.

- **Modern:** the guitars are blended into the band render, then the whole mix
  gets a light master (gentle EQ, glue compression, −14 LUFS).
- **60s:** the band gets the 60s treatment on its own (tape slowed one
  semitone to F minor, warm EQ, tape saturation, room). Then it is mixed with
  the 60s remix of the guitar version, which is already in F minor, so nothing
  is processed twice. In the coda the guitars rise to level with the band,
  then lead it by about 4–6 dB in the riff and ending.

## Files

- `Friday Night - Tear and Smile.flac`: the modern master (−14 LUFS)
- `Friday Night - Tear and Smile (60s).flac`: the 60s version (−14 LUFS)
- `Friday Night - Tear and Smile.mid`: the arrangement
- `cover.png` / `cover.svg`: the hand-drawn night cover (square)
- `cover-vertical.png` / `.svg`: the same, vertical for stories
- `cover-purple.png` / `.svg` and `cover-vertical-purple.png` / `.svg`:
  the minimalist purple covers, a pair with the Friday Afternoon cover
- `tools/`: stdlib-only Python that rebuilds the MIDI from `tools/src.mid`
  (`cd tools && python3 verify.py` rebuilds the MIDI and checks that every
  note fits its chord)
