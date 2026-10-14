# Summer in the Autumn: project memo

*Лято през есента* · Rado · 30 September – 14 October 2026

## In one paragraph

A short summer melody, played by Rado on acoustic guitar, became a full song over two weeks and 58 versions. It went from a guitar transcription to a band arrangement with piano, bass, drums, a muted Strat and a Gilmour-style solo, then got lyrics (Rado and Asya), a mastered final mix, a cover, a Facebook story, and a home in Rado's GitHub music repository. Still to come: Asya's B2 lyrics and the vocal recording.

## Final state

| | |
|---|---|
| **Title** | Summer in the Autumn / Лято през есента (instrumental: "Summer in the Autumn (Instrumental)") |
| **Key, tempo, length** | D major · 120 BPM · 4/4 · 3:24 |
| **Arrangement** | v58: piano, lead_guitar_A, muted_strat, bass, drums, solo_guitar |
| **Mix (FL Studio Mobile)** | Piano split into main and coda tracks, coda piano +5 dB; muted Strat sound; cello removed |
| **Master** | −10.3 LUFS, true peak −1.5 dBFS, no clipping (chosen by Rado and Asya over a hotter −8.6 LUFS version) |
| **Cover** | The autumn-walk picture: square crop for SoundCloud, wide for YouTube and Facebook |
| **Home** | GitHub music repo, folder `summer-in-the-autumn`, next to *and-then-i-met-you* and *waking-running-dancing* |
| **License** | CC BY-SA 4.0 |

### Song map

| Time | Section | Character |
|---|---|---|
| 0:00 | A1 | Bass walk-up A–B–C# straight into the melody; ballad piano, muted Strat |
| 0:31 | B1 | "Thunder": heavy low end, Bach-style piano arpeggios; Asya's rap |
| 0:59 | A2 | "Пак ще се срещнем": straight-8th Strat pulse |
| 1:31 | B2 | The biggest thunder; B2 lyrics still to be written |
| 1:59 | A3 | Autumn: the guitar duet |
| 2:31 | Coda | The solo; the piano answers it, then plays along; the brightest part ("sun") |

## How it got here

| Dates | Versions | What happened |
|---|---|---|
| 30 Sep | v1–v8 | Guitar recording transcribed to MIDI and cleaned: steady 120 BPM, real strums, missing notes restored |
| 30 Sep | v9–v12 | Grown into a full song: A–B–A′–B2–A3–outro, with the guitar duet |
| 30 Sep – 1 Oct | piano p1–p13 | Piano replaces the rhythm guitar; the first A follows Rado's strum rhythm |
| 1–3 Oct | v14–v22 | Bass and drums, the A–B–C# intro, the 26-bar coda with the Comfortably-Numb-style solo ("The coda is great!!!") |
| ~3 Oct | — | First release on SoundCloud as *Our Secret Summer* |
| 3–7 Oct | v23–v39 | Band arrangement refined |
| 9 Oct | v40–v47 | Renamed *Our Summer*; rap guide for Asya's B1 verse; cellos tried in B and A3 (A3 cello rejected: "A3 belongs to the guitar duet") |
| 10 Oct | — | *Our Blue Summer* instrumental; first story video from Gemini clips |
| 12 Oct | v48–v55 | A sections modernised: ballad piano on the original A rhythm, muted guitar patterns, cello out of the A sections, opening tightened to the bass walk-up |
| 13 Oct | v56–v58 | Muted Strat accents the melody's anticipations; coda rebuilt: the piano answers and joins the solo, Strat patterns A1/A2/A3 by stage. **v58 = final** |
| 13 Oct | master | First export clipped badly (−4.1 LUFS, 9% of samples clipped); clean re-export, then mastered |
| 13–14 Oct | — | Title chosen, cover chosen, 10 s Facebook story, GitHub |

## Decisions worth remembering

- **Titles tried:** Summer → Our Secret Summer → Our Summer → Our Blue Summer → Blue Summer, Golden Autumn → Thunder in the Summer, Sun in the Autumn → **Summer in the Autumn**.
- **Cello:** good in B, wrong in A3 (tried as harmony and as melody; both rejected), then removed completely.
- **A sections:** the "modern" rewrite only worked once it went back to the original A strum rhythm.
- **Loudness:** don't push the master fader into clipping for energy. Export clean, then master with a limiter, and keep the build between sections.
- **Artwork:** filters can't make an AI picture look hand-made. Pick or regenerate pictures with strokes everywhere, orange against blue, and people in movement (see the style checklist in `video/prompts.txt`).

## Technical notes

- **MIDI:** 480 ticks per beat; one bar = 1920 ticks = 2 s; written by a custom writer (pure Python, no packages).
- **Generator:** `generator/generate.py` rebuilds the final MIDI from the original guitar take (fixed random seeds, identical output every time).
- **Rub check:** every version was checked for clashing notes (semitones, minor 9ths, major 7ths, tritones) between melody, bass, solo and piano. The final has 0.
- **Velocity limit:** velocity can't go above 127, so big volume changes have to come from the mixer faders.

## Open items

- [ ] Asya: B2 lyrics, then record the vocals (A sections, B1 rap, B2, coda)
- [ ] When the vocals exist, thin the piano under the rap
- [ ] Add the SoundCloud and YouTube links to the README
- [ ] Upload the instrumental to SoundCloud as "Summer in the Autumn (Instrumental)" with the square cover; set the old *Our Blue Summer* track to private
- [ ] Optional: the thunder picture (prompt in Part 8 of `video/prompts.txt`), or a real drawing by your son for the vocal version's cover

## Credits

- **Music:** composed and performed by Rado; arrangement developed with Claude
- **Lyrics:** Rado (A sections), Asya Gankova (B1)
- **Vocals:** Asya Gankova
- **Art:** AI-assisted (Copilot, Gemini)
