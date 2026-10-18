# Summer in the Autumn
### Лято през есента

![Summer in the Autumn - cover](art/cover-square.jpg)

A love story told in the seasons of a life: a summer meeting under the linden trees, years apart, finding each other again, then walking together into a golden autumn with children's laughter around them. Thunder in the summer, sun in the autumn.

It began as one short phrase Rado played on acoustic guitar and grew, version by version, into a full band arrangement with piano, bass, drums, a muted Strat and a closing guitar solo.

**D major · 120 BPM · 4/4 · 3:24**

## Listen

- SoundCloud: *(add link)*
- YouTube: *(add link)*

## Song map

| Time | Section | What happens |
|---|---|---|
| 0:00 | A1 | Bass walk-up A–B–C# into the guitar melody; ballad piano, muted Strat |
| 0:31 | B1 | The "thunder": heavier low end, Bach-style piano arpeggios. "Ех, училище, приятели, мечти…" |
| 0:59 | A2 | "Пак ще се срещнем": the meeting again, straight-8th Strat pulse |
| 1:31 | B2 | The biggest thunder; the most low end in the song. "Първи наш дом, нов живот…" |
| 1:59 | A3 | Autumn: the guitar duet, octave-doubled piano |
| 2:31 | Coda | "Лято, лято е... Есен, есен е": solo guitar; the piano joins in, answers and finally plays with it; the brightest, warmest part |

## What's here

| Path | Contents |
|---|---|
| `midi/summer-in-the-autumn-v58.mid` | The final arrangement: piano, lead_guitar_A, muted_strat, bass, drums, solo_guitar |
| `midi/milestones/` | Key stages: cleaned guitar transcription (v8), first full arrangement (v12), first band version, v47 (with cello and the rap guide) |
| `generator/generate.py` | Builds the final MIDI from the original guitar take. Pure Python 3, no packages |
| `audio/summer-in-the-autumn-master.flac` | Final master: −10.3 LUFS, true peak −1.5 dBFS |
| `lyrics/` | Lyrics in Bulgarian and English (including the B1 rap version); rhythm guide for the rap |
| `video/prompts.txt` | Every image and video prompt used for the story video, plus the style checklist |
| `art/` | Cover (square for SoundCloud, wide for YouTube) |
| `CHANGELOG.txt` | Version log from v40 to the final master |

## Rebuild the MIDI

```sh
python3 generator/generate.py
```

The random seeds are fixed, so you always get the same `midi/summer-in-the-autumn-v58.mid`. Timing is 480 ticks per beat: one bar is 1920 ticks, or 2 seconds.

In FL Studio Mobile the final mix splits the piano into a main track and a coda track, with the coda piano raised +5 dB. The muted_strat track uses a muted Stratocaster sound.

## Credits

- **Music:** composed and performed by Rado (acoustic guitar). The arrangement was developed with Claude (Anthropic) over many versions.
- **Lyrics:** Rado (A, B1 and B2 sections); B1 rap version by Asya Gankova
- **Vocals:** Asya Gankova (vocal version in progress)
- **Art:** AI-assisted illustrations (Copilot, Gemini)

## License

[CC BY-SA 4.0](LICENSE.md): share and adapt with credit, under the same license.
