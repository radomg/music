# Snow in March / Old Class (12A)

Music and lyrics: Rado (2026)

The tune started as an instrumental, "Snow in March". Rado liked it enough to write lyrics for it, a song for his old school class, 12А.

- **Snow in March.flac**: the instrumental version. A tenor sax plays the melody: distorted in the verses and choruses, clean and tender at the start of the last verse, then building into the final D.
- **Old Class (12A).flac** (Bulgarian: Стария клас (12А)): the vocal version, sung by Rado, mixed in a mid-60s style (warm, compressed, double-tracked, echo-chamber reverb).

## Details

- Key: D major
- Tempo: 140 BPM grid, felt as a 70 BPM half-time
- Time signature: 4/4
- Both mixes open with a one-bar intro of the rhythm guitar alone.

## Structure (140 BPM bars, without the intro bar)

| Section | Bars | Contents |
|---|---|---|
| A1 | 1–14 | verse 1 |
| A2 | 15–26 | verse 2 |
| B1 | 27–42 | chorus |
| A3 | 43–54 | "Тази песен е за нас…", then a synth solo |
| B2 | 55–70 | instrumental: solo guitar, then the Berlin Lead synth |
| A4 | 71–84 | last verse and ending |

## MIDI parts (`midi/`, 140 BPM, all start at bar 1)

| File | Part | BandLab sound |
|---|---|---|
| rhythm_guitar.mid | 16th-note strumming with pushes that follow the vocal phrasing | acoustic guitar |
| bass_808.mid | hook-based riffs | 808 / synth bass |
| drums.mid | modern half-time groove in A, four-on-the-floor in B | modern kit (GM drums, channel 10) |
| berlin_lead.mid | stabs on the guitar pushes, plus solos | Berlin Lead |
| solo_guitar.mid | answers in the vocal rests, rhythm chops, solo with bends | electric guitar |
| tenor_sax.mid | the melody an octave up, with scoops, vibrato and a final build | tenor sax |

The pitch-bend range is ±2 semitones (set in the files).

## How it was made

Made in December 2026 by Rado in BandLab (Android), with Claude for analysis, arrangement, MIDI writing and mixing.

1. **The starting point.** Rado's own recording of the tune: rhythm guitar and solo guitar, played live without a click. He converted it to MIDI, wrote the lyrics, and recorded a guide vocal over it. He took out some of the solo guitar to leave room for the voice.
2. **Analysis.** The two recordings (with and without the voice) share the same guitar take, so subtracting one from the other isolated the vocal. Rado then supplied a cleaner separated vocal, and that was used. The chords, form and melody were worked out from the MIDI and the audio: D major, with the A A B A form and the G → Gm turn as the heart of the song.
3. **A steady grid.** The guitar parts were rebuilt on a strict 140 BPM grid. The vocal was gently time-stretched onto the grid (less than 10% almost everywhere), so the voice and the new band would line up.
4. **Structure.** Rado reshaped the form. Halfway through A3 the voice stops and a solo takes over, B2 became an instrumental chorus, and A4 brings the voice back for the ending.
5. **Rhythm guitar.** Rado's original strumming felt dull. An eighth-note pattern on the 140 grid sounded frantic, because the song is felt at 70 BPM. The final pattern follows the vocal phrasing: 16th pushes just before beats 2 and 3, and on the 4&, always playing the arriving chord.
6. **A modern band.** Classic walking bass and backbeat drums sounded too 60s/70s, so they became an 808 bass with hook riffs, a half-time groove in A, and a four-on-the-floor drop in B. The Berlin Lead (first an organ, then an electric piano) comps on the guitar pushes and trades solos with the solo guitar, colouring the chords: the B♭ on the Gm, a #9 on the E7, diminished runs on the A7, and a D7#9 at the end. The solo guitar answers the voice, plays rhythmic chops, and solos with pitch-wheel bends.
7. **The vocal.** Off-pitch notes were corrected only where needed (42 of 179 notes), with no other effects on the voice, and a soft double was added. The crack in the last long note was repaired with Rado's own steady D from the same note. His favourite, deliberately expressive lines in the last verse were kept.
8. **The sax version.** The tenor sax first played the melody with added sax phrasing. Following Rado's raw pitch made it sound unnatural and out of tune, and the low register was inaudible. In the final part, the notes are the written melody an octave up, the scoops and dynamics are shaped by Rado's singing, the verses push with the band, the last verse starts tender, and from "Частица от нас" it builds into the final D. A distorted take is used in the verses and the climax, and a clean take in the tender part.
9. **Mixing.** Mixed from separate WAV tracks exported from BandLab. The dull sound had three causes: dark guitar and organ presets (almost nothing above 8 kHz), a boxy area around 800 Hz–1 kHz, and BandLab's 128 kbps mixdown export. The fixes were a gentle exciter on the guitars and drums, mid cuts, a mono low end, soft-clipping the drum peaks, a stereo double on the rhythm guitar, section level rides so the song builds, and a master at −14 LUFS with peaks at −1.2 dB.

### BandLab (Android) lessons

- A multi-track MIDI file imports as a single track, so import one MIDI file per instrument.
- Leading silence in a MIDI region can get trimmed, which shifts the part. A velocity-1 marker note at bar 1 prevents this.
- Watch the project tempo. A 70 BPM file in a 140 BPM project plays at double speed.
- The phone app exports mixdowns only as 128 kbps m4a. Export single tracks as WAV, or download a WAV mixdown from BandLab Web.
- Turn BandLab's Mastering off before exporting, and keep track faders low enough that the exports don't clip.

## Lyrics

### 12А

Тази песен е за нас,
да се завърнем отново в клас.
Бяхме приятели добри,
помниш ли онези дни?
Ти ела отново в 9-ти А.

Хей, тази песен е за нас,
да си спомним стария клас,
как животът бе пред нас,
не губихме нито ден, ни час.
Върни се сега
отново в 10-ти А.

А как изследвахме безкрайно
тайните незнайни
на този свят край нас.
И как очаквахме с надежда
всяка наша среща,
всеки нов ден.

Тази песен е за нас,
да не забравим
стария клас.

*— инструментал —*

Тази песен е за нас,
да не забравим
стария клас.
Ще минат още много дни,
сняг в косите ще вали,
частица от нас
остава в 12-ти клас.

### 12A (English translation)

This song is for us,
so we can go back to class once more.
We were such good friends,
do you remember those days?
Come on back to 9th A.

Hey, this song is for us,
to remember our old class,
how life lay ahead of us,
we never lost a single day or hour.
Come back now,
back to 10th A.

And how endlessly we explored
the hidden, unknown secrets
of this world around us.
And how we waited, full of hope,
for every time we met,
for every new day.

This song is for us,
so we won't forget
our old class.

*— instrumental —*

This song is for us,
so we won't forget
our old class.
Many more days will pass,
snow will fall upon our hair,
a little piece of us
stays in 12th grade.
