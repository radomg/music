# Source

Python 3, standard library only. Every module writes plain MIDI bytes.

## Modules

| File | Does |
|------|------|
| `build_arpeggio.py` | the acoustic version: ground, sections, medley, output |
| `build_band.py` | the band version — generated, see below |
| `groove.py` | swing, accent maps, humanize, chord-aware damping |
| `strum.py` | picking-hand model for the Running section |
| `expression.py` | pitch bend: vibrato, slides, scoops |
| `drums.py` | kit patterns, one per section |
| `solos.py` | lead lines — generated, see below |
| `harmony.py` | parallel-thirds harmoniser for Dancing |
| `medley_solo.py` | the continuous line across the medley — generated |
| `blue.py` | blue note placement and resolution |
| `transitions.py` | sustains and pickups across section boundaries |
| `vocal.py` | a sung line for Waking (not enabled by default) |
| `verify_band.py` | checks the output rather than trusting it |

## Generated files

Three files are written by generators rather than edited by hand:

- `solos.py` ← `gen_solos.py`
- `medley_solo.py` ← `gen_medley_solo.py`
- `build_band.py` ← `make_band.py` (patches `build_arpeggio.py`)

Edit the generator and re-run it; do not edit the output.

The solo generators exist for a specific reason. Written by hand and checked
afterwards, the first set of lines had 24 wrong notes out of 62 — the grid
positions did not map to the beats they appeared to. Choosing each pitch from
the chord actually sounding at that position makes the error impossible
rather than merely detectable. The contour is chosen; the correctness follows.

## Things that bite

**The ground never moves.** A passing tone that would resolve over a moving
progression just sits there being wrong, because the same chord is still
underneath a bar later. Every note has to belong to the beat it lands on.

**Dancing is in triplets.** Its solo and its kit both have to count in thirds
of a beat. Both were written on a 16th grid first, and both were audibly
wrong before that was found.

**Running anticipates.** The strum strikes the next chord a 16th early on two
beats per phrase. A solo note there must come from the chord *arriving*, not
from the beat the grid says.

**Pitch bend is per channel.** Any voice that must stay in tune while another
bends needs its own channel. The bend-free build is the default because a
synth with the wrong bend range renders the piece badly out of tune.

**Percussion has no length.** The medley filter drops notes clipped to stubs
at bar lines, using a 70-tick floor. Drum hits are 60 ticks. They were all
being silently deleted.

## Verification

`verify_band.py` re-parses the written MIDI and checks harmony, chord tones,
blue note resolution, channel assignment, drum ranges, duplicate-pitch
overlaps and the final chord. It found most of the bugs listed above.
