s = open('build_arpeggio.py').read()

s = s.replace("import strum as S", "import strum as S\nimport drums as DR\nimport solos as SO\nimport vocal as VO\nimport medley_solo as MS\nimport harmony as HA\nimport blue as BL\nimport transitions as TR")

s = s.replace(
"DRONE_CH     = 4",
"""VOCAL_CH     = 6           # the sung line, own track so it can take a voice
VOCAL_PROGRAM = 53         # 53 Voice Aahs. 54 Voice Oohs, 52 Choir Aahs
SOLO_CH      = 5           # lead line, own track and patch
SOLO_PROGRAM = 26          # 26 Jazz Guitar. 24 nylon / 56 trumpet also work
DRUM_CH      = 9           # GM percussion is channel 10, zero-indexed as 9
DRONE_CH     = 4""")

s = s.replace(
"def write_midi(path, gtr, low, high, drone, bass, name, bends=None):",
"def write_midi(path, gtr, low, high, drone, bass, name, bends=None,\n               solo=None, kit=None, voc=None):")
s = s.replace(
'''    if drone:
        tracks.append(notes_to_track(drone, "Drone", DRONE_PROGRAM, DRONE_CH))''',
'''    if drone:
        tracks.append(notes_to_track(drone, "Drone", DRONE_PROGRAM, DRONE_CH))
    if voc:
        tracks.append(notes_to_track(voc, "Vocal", VOCAL_PROGRAM, VOCAL_CH))
    if solo:
        tracks.append(notes_to_track(solo, "Solo", SOLO_PROGRAM, SOLO_CH))
    if kit:
        # no program change - channel 10 is percussion by definition
        tracks.append(notes_to_track(kit, "Drums", 0, DRUM_CH))''')

s = s.replace(
"    g, lo, b, extras, high, drone = [], [], [], [], [], []",
"    g, lo, b, extras, high, drone = [], [], [], [], [], []\n    solo, kit, voc = [], [], []")
s = s.replace(
'''        plan = cfg.get("high_melody")''',
'''        if cfg.get("vocal"):
            voc += VO.build(r, offset + r * BAR)
        # Solo and kit enter with the bass. Where a section holds its bass
        # back, the whole band holds back with it - otherwise the "late entry"
        # is only the bass arriving into a texture that was already full.
        band_from = cfg.get("late_bass_from", 0) if cfg.get("late_bass") else 0
        # the solo can be held back on its own (Waking wants the theme bare
        # first), but where the BASS is late the whole band waits with it
        solo_from = max(band_from, cfg.get("solo_from", 0))
        if cfg.get("solo") and r >= solo_from:
            sn = SO.build(cfg["solo"], r, offset + r * BAR)
            if cfg.get("solo_second_bar_only"):
                # every OTHER bar: the section's own rhythm track is the point
                # of it, and a solo running continuously over the top takes
                # that away. Answering every second bar leaves the texture
                # exposed half the time.
                sn = [n for n in sn if (n[1] - offset - r * BAR) >= 4 * BEAT]
            if r == solo_from and cfg.get("solo_skip_bar"):
                # drop the first BAR of the entry phrase, not the whole
                # phrase: a phrase is two bars, so solo_from=1 alone pushed
                # the entry to bar 3 when bar 2 was wanted
                sn = [n for n in sn if n[1] >= offset + r * BAR + 4 * BEAT]
            if cfg.get("double_stops"):
                # thicken the pushes only - the loudest section wants weight
                # where the band leans, not everywhere
                sn = sn + HA.double_stops(sn, set(cfg["double_stops"]),
                                          offset=offset)
            if cfg.get("harmonise"):
                # both lines go to the same track, so it reads as one thicker
                # instrument rather than two players
                # a delay per phrase, if given: the harmony drifts further
                # behind the lead as the section goes on, so the two guitars
                # start fused and end up trading
                per = cfg.get("harm_delay_per_phrase")
                d = per[r % len(per)] if per else cfg.get("harm_delay", 4)
                alt = cfg.get("harm_alt") if not per else (
                    d if isinstance(d, list) else None)
                sn = sn + HA.harmonise(
                    sn, delay=(d if not isinstance(d, list) else 4),
                    alternate=alt)
            solo += sn
        if cfg.get("kit") and r >= band_from:
            kit += DR.render(cfg["kit"], offset=offset + r * BAR,
                             vel_scale=cfg.get("kit_gain", 1.0),
                             sixteenth=cfg.get("kit_step", DR.S16))
        plan = cfg.get("high_melody")''')
s = s.replace(
'''    b = apply_groove(b, cfg, bass=True)
    bends = []''',
'''    if solo and cfg.get("blue"):
        solo = BL.decorate(solo, offset=offset,
                           max_per_phrase=cfg.get("blue_max", 2))
    if solo:
        cfg_s = {k: v for k, v in cfg.items() if k != "voice_accent"}
        cfg_s["seed"] = cfg.get("seed", 7) + 130
        solo = apply_groove(solo, cfg_s)
    if voc:
        # a sung line does not swing with the guitar and does not take the
        # accent map - it has its own rhythm, which is the whole point of it
        voc = G.humanize(voc, seed=cfg.get("seed", 7) + 160,
                         time_jitter=4, vel_jitter=5)
        voc = G.sanitize(voc)
    if kit:
        # the kit keeps the true beat: it takes the section's swing so it sits
        # with the guitar, but no accent map and minimal jitter. A drummer who
        # drifts is a different problem from a guitarist who does.
        if cfg.get("swing"):
            kit = G.swing(kit, cfg["swing"], grid=cfg.get("grid", E8TH))
        kit = G.humanize(kit, seed=cfg.get("seed", 7) + 200,
                         time_jitter=3, vel_jitter=8)
        kit = G.sanitize(kit)

    b = apply_groove(b, cfg, bass=True)
    bends = []''')
s = s.replace("    return g, lo, high, drone, b, bends",
              "    return g, lo, high, drone, b, bends, solo, kit, voc")

s = s.replace(
'''        g, lo, high, drone, b, bends = section_notes(fn, cfg)
        if not use_bend and lo:
            # the split exists only so bend can reach one voice without
            # dragging the other. With no bend it is pure risk - fewer
            # channels, fewer ways a player can mishandle the file.
            g, lo = G.sanitize(g + lo), []
        path = os.path.join(outdir, FILENAMES[slug])
        write_midi(path, g, lo, high, drone, b, name, bends)
        written.append((path, len(g) + len(lo) + len(high) + len(drone),
                        len(b), len(bends)))''',
'''        g, lo, high, drone, b, bends, solo, kit, voc = section_notes(fn, cfg)
        if not use_bend and lo:
            g, lo = G.sanitize(g + lo), []
        path = os.path.join(outdir, FILENAMES[slug])
        write_midi(path, g, lo, high, drone, b, name, bends, solo, kit, voc)
        written.append((path, len(g) + len(lo) + len(high) + len(drone),
                        len(b), len(solo) + len(kit) + len(voc)))''')

s = s.replace(
"    allg, alllo, allhi, alldr, allb, allbend = [], [], [], [], [], []",
"    allg, alllo, allhi, alldr, allb, allbend = [], [], [], [], [], []\n    allsolo, allkit, allvoc = [], [], []")
s = s.replace(
'''        g, lo, high, drone, b, bends = section_notes(fn, cfg)
        if not use_bend and lo:
            g, lo = G.sanitize(g + lo), []''',
'''        g, lo, high, drone, b, bends, solo, kit, voc = section_notes(fn, cfg)
        if not use_bend and lo:
            g, lo = G.sanitize(g + lo), []''')
s = s.replace(
'''        allbend += [(t + pos, v) for t, v in bends]''',
'''        placed = [(p, s + pos, l, v) for p, s, l, v in solo]
        if allsolo and placed:
            # Bridge the hole at a section boundary. Four of the six leave a
            # gap of five beats or more, because the incoming section holds
            # its solo back; ten beats at Waking -> Running is long enough
            # that the lead reads as having stopped rather than paused.
            prev = max(allsolo, key=lambda n: n[1] + n[2])
            nxt = min(placed, key=lambda n: n[1])
            hole = nxt[1] - (prev[1] + prev[2])
            if hole > 3 * BEAT:
                # Scale the bridge to the hole. A fixed two-beat sustain plus
                # a three-note pickup left six beats of silence at the longest
                # boundary - the device has to grow with the gap or it only
                # trims the edges of it.
                beats = hole / float(BEAT)
                hold = min(4, max(2, beats * 0.35)) * BEAT
                lead = 5 if beats > 8 else (4 if beats > 5 else 3)
                allsolo.remove(prev)
                allsolo.append(TR.sustain(prev, prev[1] + prev[2] + int(hold),
                                          section_start=pos - REPEATS * BAR))
                allsolo += TR.pickup(nxt[0], nxt[1], section_start=pos,
                                     count=lead)
        allsolo += placed
        allkit += [(p, s + pos, l, v) for p, s, l, v in kit]
        allvoc += [(p, s + pos, l, v) for p, s, l, v in voc]
        allbend += [(t + pos, v) for t, v in bends]''')

# medley carries solo and kit
s = s.replace("    outg, outlo, outhi, outdr, outb = [], [], [], [], []",
              "    outg, outlo, outhi, outdr, outb = [], [], [], [], []\n    outso, outkt, outvo = [], [], []")
s = s.replace(
'''            g, lo, high, drone, b, _bends = section_notes(fn, cfg)
            if not use_bend and lo:
                g, lo = G.sanitize(g + lo), []
            cache[si] = (g, lo, high, drone, b)
        g, lo, high, drone, b = cache[si]''',
'''            g, lo, high, drone, b, _bends, solo, kit, voc = section_notes(fn, cfg)
            if not use_bend and lo:
                g, lo = G.sanitize(g + lo), []
            cache[si] = (g, lo, high, drone, b, solo, kit, voc)
        g, lo, high, drone, b, solo, kit, voc = cache[si]''')
s = s.replace(
'''        for src, out in ((g, outg), (lo, outlo), (high, outhi),
                         (drone, outdr), (b, outb)):''',
'''        for src, out in ((g, outg), (lo, outlo), (high, outhi),
                         (drone, outdr), (b, outb), (solo, outso),
                         (kit, outkt), (voc, outvo)):''')
s = s.replace("    return outg, outlo, outhi, outdr, outb",
              "    return outg, outlo, outhi, outdr, outb, outso, outkt, outvo")
s = s.replace(
'''            mg, mlo, mhi, mdr, mb = build_medley(use_bend, pos, cache)''',
'''            mg, mlo, mhi, mdr, mb, mso, mkt, mvo = build_medley(use_bend, pos, cache)''')
s = s.replace(
'''            allb += mb
''',
'''            allb += mb
            allsolo += MS.build(pos)
            allkit += mkt
            allvoc += mvo
''')
s = s.replace("    alldr = G.sanitize(alldr)",
              "    alldr = G.sanitize(alldr)\n    allsolo, allkit = G.sanitize(allsolo), G.sanitize(allkit)\n    allvoc = G.sanitize(allvoc)")
s = s.replace(
'''    write_midi(path, allg, alllo, allhi, alldr, allb,
               "Rado's Dance", allbend)
    return (path, len(allg) + len(alllo) + len(allhi) + len(alldr),
            len(allb), len(allbend))''',
'''    write_midi(path, allg, alllo, allhi, alldr, allb,
               "Waking Running Dancing Talking Sitting Smiling Dreaming",
               allbend, allsolo, allkit, allvoc)
    return (path, len(allg) + len(alllo) + len(allhi) + len(alldr),
            len(allb), len(allsolo) + len(allkit) + len(allvoc))''')

attach = [
    ('("00_theme",   "Waking",',   'kit=DR.WAKING, kit_gain=0.85, blue=True, solo="00_theme", solo_from=0, solo_skip_bar=True,'),
    ('("01_chords",  "Running",',  'kit=DR.RUNNING, blue=True, double_stops=(7, 23), solo="01_chords",'),
    ('("3b_triplet", "Dancing",',  'kit=DR.DANCING, kit_step=160, solo="3b_triplet", harmonise=True, harm_delay_per_phrase=[120, 160, 120, 160],'),
    ('("3c_travis",  "Talking",',  'kit=DR.TALKING, blue=True, solo="3c_travis",'),
    ('("3d_cascade", "Sitting",',  'kit=DR.SITTING, kit_gain=0.8, solo="3d_cascade", solo_from=0, solo_second_bar_only=True,'),
    ('("3e_contour", "Smiling",',  'kit=DR.SMILING, blue=True, solo="3e_contour",'),
    ('("3f_sparse",  "Dreaming",', 'kit=DR.DREAMING, kit_gain=0.8, solo="3f_sparse", solo_from=0, solo_skip_bar=True,'),
]
for anchor, extra in attach:
    i = s.index(anchor)
    j = s.index("dict(", i) + 5
    s = s[:j] + extra + " " + s[j:]

s = s.replace('"out_arp")', '"out_band")')

open('build_band.py', 'w').write(s)
print("build_band.py written")
