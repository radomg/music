"""Chord vocabulary and song form for 'Daddy'."""
N = 'C C# D D# E F F# G G# A A# B'.split()


def pc(*names):
    return tuple(N.index(n) for n in names)


# chord -> (chord tones, bass pitch class)
CHORDS = {
    "D7":   (pc("D", "F#", "A", "C"), N.index("D")),
    "A7":   (pc("A", "C#", "E", "G"), N.index("A")),
    "G":    (pc("G", "B", "D"), N.index("G")),
    "D/F#": (pc("D", "F#", "A"), N.index("F#")),
    "Em":   (pc("E", "G", "B"), N.index("E")),
    "Dm":   (pc("D", "F", "A"), N.index("D")),
    "F":    (pc("F", "A", "C"), N.index("F")),
    "C":    (pc("C", "E", "G"), N.index("C")),
    "Am":   (pc("A", "C", "E"), N.index("A")),
    "D":    (pc("D", "F#", "A"), N.index("D")),
}

# diatonic scale available over each chord (for melodic/passing notes)
SCALES = {
    "D7":   pc("D", "E", "F#", "G", "A", "B", "C"),
    "A7":   pc("A", "B", "C#", "D", "E", "F#", "G"),
    "G":    pc("G", "A", "B", "C", "D", "E", "F#"),
    "D/F#": pc("D", "E", "F#", "G", "A", "B", "C"),
    "Em":   pc("E", "F#", "G", "A", "B", "C", "D"),
    "Dm":   pc("D", "E", "F", "G", "A", "B", "C"),
    "F":    pc("F", "G", "A", "B", "C", "D", "E"),
    "C":    pc("C", "D", "E", "F", "G", "A", "B"),
    "Am":   pc("A", "B", "C", "D", "E", "F", "G"),
    "D":    pc("D", "E", "F#", "G", "A", "B", "C#"),
}

A_SECTION = [("G", 4, 1), ("D/F#", 4, 1), ("Em", 4, 1), ("A7", 4, 1),
             ("G", 4, 1), ("D/F#", 4, 1), ("Em", 4, 1), ("A7", 4, 2)]
B_SECTION = [("Dm", 4, 1), ("F", 4, 1), ("C", 4, 1), ("A7", 4, 1),
             ("Dm", 4, 1), ("F", 4, 1), ("C", 4, 1), ("A7", 4, 2)]


def form_for(version):
    # (chord, nominal beats, allowed deviation)
    if version == "1":
        intro = [("D7", 4, 2)]
        turn = [("D7", 3, 2)]
    else:
        intro = [("A7", 4, 2)]
        turn = []
    # v3 resolves to D major (Picardy third) after the Dm
    ending = [("Dm", 4, 2), ("D", 8, 6)] if version == "3" else [("Dm", 8, 7)]
    return intro + A_SECTION + B_SECTION + turn + A_SECTION + ending
