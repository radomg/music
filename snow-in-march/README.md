# Snow in March / Old Class (12A)

Music and lyrics: Rado (2026)

The tune started as an instrumental, "Snow in March". Rado liked it enough to write lyrics for it, a song for his old school class, 12А.

- **Snow in March.flac**: the instrumental version. A tenor sax plays the melody: distorted in the verses and choruses, clean and tender at the start of the last verse, then building into the final D.
- **Old Class (12A).flac** (Bulgarian: Стария клас (12А)): the final vocal version. Rado sings it, with the vocal mixed in a mid-60s style: warm, compressed, double-tracked, with echo-chamber reverb. A distorted tenor sax plays a horn part in harmony with the Berlin Lead in the solos, stays out of the chorus, and comes in at "Частица от нас" to rise with the voice into the final D.

- **Snow in March - full band melodic.flac**: the final guitar version, 30 December 2026. The whole band, with a lead guitar playing the sung melody in long gliding notes, a harmony guitar a 5th or 6th above it, and the solo guitar answering between the phrases. The rhythm guitar drives it.
- **Snow in March - two guitars.flac**: the intimate version. Only the lead and harmony guitars, with a 60s amp sound (tape echo on the lead, spring reverb). While they rest, the Berlin Lead, the sax and the solo guitar take over. There are no drums, bass or rhythm guitar, and no intro.

- **cover.png**: the cover, 1220 × 1220, retro 80s style. It shows an evening classroom by the window, an acoustic guitar, an old school chair with a heart carved into it, the class photo, cassettes and a boombox, with "Old Class 12A" lettered across it.

## Details

- Key: D major
- Tempo: 140 BPM grid, felt as a 70 BPM half-time
- Time signature: 4/4
- The full mixes open with the rhythm guitar alone: two bars on the 140 grid, which feels like one bar at 70. "Two guitars" starts straight on the melody.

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
| tenor_sax.mid | the melody an octave up, with scoops, vibrato and a final build (the lead in "Snow in March"; in "Old Class (12A)" only the ending from "Частица от нас" is used) | tenor sax |
| sax_horn_solos.mid | horn part in harmony with the Berlin Lead solos, on the band's pushes (vocal version, and both guitar versions). This file was transcribed back from the recorded track | tenor sax with distortion |
| lead_guitar_melodic.mid | the sung melody in long glides with slow vibrato, last verse an octave higher (full band melodic) | Clean Guitar with an amp preset |
| harmony_guitar_melodic.mid | long harmony notes, mostly a 5th or 6th above the melody (full band melodic) | same as the lead |
| lead_guitar.mid | the same melody, picked: bends, breaths, choked notes and accents (two guitars) | Clean Guitar + Classic Drive |
| solo_guitar_harmony.mid | the second guitar, in 3rds and 6ths with the melody, with slides and two-string hits (two guitars) | electric guitar |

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

10. **The final vocal version.** Rado's family preferred his voice to the instrumental. The two were combined: the 60s vocal, the sax rising at the end, and a sax horn part in the Berlin Lead solos. Doubling the synth's solo line note for note clashed, because the synth's notes keep ringing about 0.15 s after they end. Keeping only the strong notes left too little. So the final part harmonises with the synth (mostly a 3rd, 4th or 6th below), hits the band's pushes, and was checked to have no semitone or tritone rubs against the synth's ringing tails or the solo guitar.

11. **The guitar versions.** At the end of December Rado wanted to replace his voice. The sax melody was moved down an octave and given to a guitar, which sounded closer to his singing. The bends, slides, vibrato and accents were then written in: George Harrison in the verses, Gary Moore in the chorus. The timing and loudness follow how he really sang: about 30 ms ahead of the beat in the chorus, about 25 ms behind it in the last verse.
12. **The harmony guitar.** A second guitar was written in harmony with the melody. A much rougher rewrite was rejected. The first part was kept, with more slides, double hits and attack.
13. **Dynamics.** The guitar sound ignores how hard a note is played and holds every note at the same level. So the dynamics come from note lengths and breaths in the MIDI, and from note-by-note volume in the mix.
14. **Two guitars.** Rado asked for a mix with only the lead and harmony guitars. Instead of cutting the silence, the other solo instruments fill it.
15. **The melodic version.** Inspired by the mood of "Albatross", "Sun King" and the end of Abbey Road: long gliding notes and vibrato. The first attempt added new phrases and kept only 136 of the 195 sung notes, and Rado hardly recognised his song. The second kept all 195 in place and only joined them. In the full band, the harmony moved up an octave (raised from the recorded track with software), the solo guitar licks and the rhythm guitar came forward, and the guitars got rougher and quieter.

## Key decisions

- **Structure:** A3 hands over to a solo, B2 is instrumental, and A4 is the full last verse with the voice. There's a one-bar rhythm-guitar intro.
- **Feel:** 140 BPM grid, felt at 70. The rhythm guitar pushes follow the vocal phrasing, and the rhythm guitar is the leading instrument of the mix.
- **Sound:** modern and lean (808, modern kit, Berlin Lead), but Rado's own chord progression must always stay audible.
- **Vocal:** keep Rado's own voice (the guide vocal became the real one). Fix the crack on the final "клас", but keep the deliberately expressive last-verse lines as sung. Give it the 60s vocal treatment.
- **Ending:** the most important moment. A gradation from "Частица от нас" to a final D that is the loudest moment of the song.
- **Sax:** the written melody an octave up, shaped by Rado's singing, distorted for edge and clean for tenderness. It's out of the chorus, in harmony with the solos, and rises at the end.
- **Mixing:** light processing, mostly levels, EQ and a gentle master at −14 LUFS with peaks at −1.2 dB. Work from separate WAV tracks.
- **Guitar versions:** every sung note stays in its place. Ornaments may join notes, not replace them. The harmony must never hide the tune.
- **Rhythm guitar:** it must stay clearly audible in the full band, also when other guitars are added.
- **Titles:** "Snow in March" for the instrumental, "Old Class (12A)" for the vocal version. "Old Class (12A)" is the final vocal version, and "full band melodic" the final guitar version.

### BandLab (Android) lessons

- A multi-track MIDI file imports as a single track, so import one MIDI file per instrument.
- Leading silence in a MIDI region can get trimmed, which shifts the part. A velocity-1 marker note at bar 1 prevents this.
- Watch the project tempo. A 70 BPM file in a 140 BPM project plays at double speed.
- The phone app exports mixdowns only as 128 kbps m4a. Export single tracks as WAV, or download a WAV mixdown from BandLab Web.
- Turn BandLab's Mastering off before exporting, and keep track faders low enough that the exports don't clip.
- A guitar with a drive preset may ignore note velocity completely. Shape the dynamics with note lengths, and with volume in the mix.
- That sound rings for 0.2–0.3 s after a note ends. End a note at least 130 ms before the next one if the gap should be heard.
- Pitch bends of up to two semitones are followed exactly, so slides, bends and vibrato can be written in the MIDI.

## Lyric video

- Vertical 9:16, 1080 × 1920, 2:30, with Bulgarian lyrics and the English translation under each line. There is also a 16:9 version.
- It opens with a Gemini clip of an empty classroom at sunset, then 26 illustrated "Old Class 9A–12A" posters in class order. The B parts are collages and the last verse is black-and-white with falling snow.
- Built with Python, OpenCV and ffmpeg. The scripts and captions are in `video/`: `render_opus.py` makes the final version, `render_v3.py` the earlier one, and `caps_v_en.ass` holds the captions. The videos themselves are not in the repository because they are too large for git.
- `youtube.md` has the YouTube title, description and tags. `thumbnails/` has the 16:9 and 9:16 thumbnails.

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
