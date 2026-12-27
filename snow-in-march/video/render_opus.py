# Old Class (12A) - vertical lyric video, Opus cut.
# usage: python3 render_opus.py stills t1 t2 ...   |   python3 render_opus.py full
import sys, os, subprocess, glob, math
import numpy as np, cv2
from PIL import Image, ImageOps, ImageFilter
cv2.setNumThreads(1)
os.chdir('/home/claude/video')
U = '/mnt/user-data/uploads/'
W, H = 1080, 1920; FPS = 30; END = 150.37
BAR = 151200 / 44100; BEAT = BAR / 4
BG = (16, 12, 11)
AUDIO = '/home/claude/Old Class (12A) with sax.flac'

# ---------------------------------------------------------------- sources
grid = ImageOps.exif_transpose(Image.open(U + '17a5d690-image.jpg')).convert('RGB')
t3 = grid.size[0] / 3; mg = 7; src = {}
for k, n in enumerate(['9A_boy', '10A_guitar', '11A_girl', '12A_bw_guitar', '9A_girl', '10A_boy',
                       '11A_chair', '12A_boy_back', '10A_bw_girl']):
    r, c = divmod(k, 3)
    src[n] = grid.crop((int(c * t3 + mg), int(r * t3 + mg), int((c + 1) * t3 - mg), int((r + 1) * t3 - mg)))
files = {'cover_sepia': 'dee193da-image.png', 'cover_80s': '2b0293d1-image.png', 'cover_bw': 'd9f984d4-image.png',
         'cover_official': '0c485cfa-image.png',
         'N11A_port': '5b2a2e5e-image.jpg', 'N10A_port': 'def428e0-image.jpg', 'N9A_bw_port': '5a6fb4a1-image.jpg',
         'N9A_bw_land': '3648a94d-image.jpg', 'N11A_box': 'f9b612c1-image.jpg', 'N12A_boy': '75440455-image.jpg',
         'N10A_guitar': '7e2496d5-image.jpg', 'N9A_girl': '9e1b222e-image.jpg', 'N12A_back': '03c77f91-image.jpg',
         'N12A_port': 'e21b3acc-image.jpg', 'N11A_boy_port': '2082610c-image.jpg', 'N9A_girl_port': '1059b5af-image.jpg',
         'N10A_bw_girl_port': '29f0e663-image.jpg'}
for n, f in files.items():
    src[n] = ImageOps.exif_transpose(Image.open(U + f)).convert('RGB')

_base = {}
def base(n, w, h, zmax=1.2):
    """source resized so that it covers w x h at zoom zmax (sharpened if upscaled a lot)."""
    key = (n, w, h, zmax)
    if key not in _base:
        im = src[n]; sw, sh = im.size
        s = max(w / sw, h / sh) * zmax
        nw, nh = max(1, round(sw * s)), max(1, round(sh * s))
        r = im.resize((nw, nh), Image.LANCZOS)
        if s > 1.8:
            r = r.filter(ImageFilter.UnsharpMask(radius=2.5 if s > 3 else 1.6, percent=65, threshold=2))
        _base[key] = np.ascontiguousarray(np.asarray(r))
    return _base[key]

def fill(n, w, h, fx=.5, fy=.5, z=1.0, rot=0.0, zmax=1.2, border=cv2.BORDER_REFLECT, bwh=None):
    """render image n into a w x h panel. fx,fy: focus 0..1 within pan range, z: zoom (>=1 covers)."""
    A = base(n, *(bwh or (w, h)), zmax); Hs, Ws = A.shape[:2]
    s = max(w / Ws, h / Hs) * z
    hw, hh = w / 2 / s, h / 2 / s
    cx = hw + (Ws - 2 * hw) * fx if Ws > 2 * hw else Ws / 2
    cy = hh + (Hs - 2 * hh) * fy if Hs > 2 * hh else Hs / 2
    if rot:
        a = math.radians(rot); ca, sa = math.cos(a) * s, math.sin(a) * s
        M = np.float32([[ca, -sa, w / 2 - ca * cx + sa * cy], [sa, ca, h / 2 - sa * cx - ca * cy]])
    else:
        M = np.float32([[s, 0, w / 2 - s * cx], [0, s, h / 2 - s * cy]])
    return cv2.warpAffine(A, M, (w, h), flags=cv2.INTER_LINEAR, borderMode=border)

def clamp(u, a=0., b=1.): return a if u < a else b if u > b else u
def ss(u): u = clamp(u); return u * u * (3 - 2 * u)
def eout(u): u = clamp(u); return 1 - (1 - u) ** 3
def ein(u): u = clamp(u); return u * u * u
def mot(u):  # gentle continuous motion: never stops dead, extrapolates past the ends
    return 0.55 * u + 0.45 * ss(u)
def lerp(a, b, u): return a + (b - a) * u

def paste_rgba(out, card, cx, cy, scale=1.0, angle=0.0, op=1.0):
    h, w = card.shape[:2]
    M = cv2.getRotationMatrix2D((w / 2, h / 2), angle, scale)
    M[0, 2] += cx - w / 2; M[1, 2] += cy - h / 2
    pts = M @ np.array([[0, 0, 1], [w, 0, 1], [0, h, 1], [w, h, 1]], np.float64).T
    x0, y0 = max(int(pts[0].min()) - 1, 0), max(int(pts[1].min()) - 1, 0)
    x1, y1 = min(int(pts[0].max()) + 2, W), min(int(pts[1].max()) + 2, H)
    if x1 <= x0 or y1 <= y0 or op <= 0: return
    M2 = M.copy(); M2[0, 2] -= x0; M2[1, 2] -= y0
    wc = cv2.warpAffine(card, M2, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR,
                        borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0, 0))
    a = wc[..., 3].astype(np.float32) * (op / 255.)
    roi = np.ascontiguousarray(out[y0:y1, x0:x1])
    out[y0:y1, x0:x1] = cv2.blendLinear(np.ascontiguousarray(wc[..., :3]), roi, a, 1 - a)

def blur_bg(n, dim=0.5, fx=.5, fy=.5):
    f = fill(n, W, H, fx, fy, 1.15)
    sm = cv2.GaussianBlur(cv2.resize(f, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 7)
    return cv2.convertScaleAbs(cv2.resize(sm, (W, H), interpolation=cv2.INTER_LINEAR), alpha=dim)

def zoomwarp(img, z, dx=0., dy=0., cx=W / 2, cy=H / 2):
    M = np.float32([[z, 0, cx * (1 - z) + dx], [0, z, cy * (1 - z) + dy]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

_cards = {}
def card(n, fx, fy, aspect=1.0, size=560, frame=26, bottom=96, shadow=True):
    """polaroid-style RGBA card"""
    key = (n, fx, fy, aspect, size)
    if key in _cards: return _cards[key]
    im = src[n]; w, h = im.size
    cw = min(w, h * aspect); ch = cw / aspect
    x0 = (w - cw) * fx; y0 = (h - ch) * fy
    ph = im.crop((int(x0), int(y0), int(x0 + cw), int(y0 + ch))).resize((size, round(size / aspect)), Image.LANCZOS)
    if cw < size * 0.9: ph = ph.filter(ImageFilter.UnsharpMask(radius=2, percent=60, threshold=2))
    pw, phh = ph.size
    cw_, ch_ = pw + 2 * frame, phh + frame + bottom; pad = 50
    can = Image.new('RGBA', (cw_ + 2 * pad, ch_ + 2 * pad), (0, 0, 0, 0))
    if shadow:
        sh = Image.new('RGBA', can.size, (0, 0, 0, 0))
        sh.paste((0, 0, 0, 165), (pad + 10, pad + 16, pad + 10 + cw_, pad + 16 + ch_))
        can = Image.alpha_composite(can, sh.filter(ImageFilter.GaussianBlur(15)))
    paper = Image.new('RGBA', (cw_, ch_), (238, 230, 214, 255))
    can.alpha_composite(paper, (pad, pad)); can.paste(ph, (pad + frame, pad + frame))
    # faint aging on the photo surface
    arr = np.array(can)
    _cards[key] = arr
    return arr

# ---------------------------------------------------------------- Gemini opening
gem_files = sorted(glob.glob('gem/orig/*.jpg'))
_gem = {}
def gem_raw(i):
    i = int(clamp(i, 0, len(gem_files) - 1))
    if i not in _gem:
        _gem[i] = cv2.cvtColor(cv2.imread(gem_files[i]), cv2.COLOR_BGR2RGB)
    return _gem[i]
GEM_END = BAR  # the whole move happens in the intro bar
def gem_pos(t):
    u = clamp(t / GEM_END, 0, 1.08)
    return 239 * (0.35 * u + 0.65 * (1 - (1 - min(u, 1)) ** 1.5))
def gem_scene(t):
    p = gem_pos(t); p2 = gem_pos(t + 1 / 60)
    sp = abs(p2 - p) * 60 / 24  # speed vs. realtime
    i = int(p)
    f = gem_raw(i)
    if sp > 1.6:  # shutter blur for the fast part
        f = cv2.addWeighted(f, 0.5, cv2.addWeighted(gem_raw(i + 1), 0.5, gem_raw(i + 2), 0.5, 0), 0.5, 0)
    z = 1.5 * (1.0 + 0.07 * ss(t / (GEM_END + 0.3)))
    M = np.float32([[z, 0, W / 2 - z * 360], [0, z, H / 2 - z * 640]])
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)

# ---------------------------------------------------------------- scene types
def S_full(sc, t, a, b):
    p = sc['p']; u = mot((t - a) / (b - a))
    fx = lerp(p[0], p[3], u); fy = lerp(p[1], p[4], u); z = lerp(p[2], p[5], u)
    rot = lerp(sc.get('r0', 0), sc.get('r1', 0), u)
    return fill(sc['n'], W, H, fx, fy, z, rot, zmax=sc.get('zmax', 1.15))

STRIP_H = 626; GAP = 21
def S_strips(sc, t, a, b, under):
    tl = t - sc['t0']; u = (t - a) / (b - a)
    out = under(t) if tl < 3 * BEAT else np.empty((H, W, 3), np.uint8)
    if tl < 3 * BEAT:
        out = cv2.addWeighted(out, 1 - 0.75 * eout(tl / (2 * BEAT)), out, 0, 0)
    else:
        out[:] = BG
    for k, (n, f0, f1) in enumerate(sc['items']):
        v = (tl - k * BEAT * 0.5) / 0.42
        if v <= 0: continue
        d = -1 if k % 2 == 0 else 1
        dx = d * W * 1.05 * (1 - eout(v))
        y = k * (STRIP_H + GAP)
        hh = STRIP_H if k < 2 else H - y
        fy = lerp(f0, f1, mot(u)); fx = lerp(.35, .65, mot(u)) if d < 0 else lerp(.65, .35, mot(u))
        panel = fill(n, W, hh, fx, fy, 1.08 + 0.06 * u, zmax=1.2)
        x0 = int(round(dx))
        if abs(x0) >= W: continue
        if x0 >= 0: out[y:y + hh, x0:] = panel[:, :W - x0]
        else: out[y:y + hh, :W + x0] = panel[:, -x0:]
    # thin cream rules between strips
    for k in (1, 2):
        y = k * (STRIP_H + GAP) - GAP
        if tl > k * BEAT * 0.5:
            out[y:y + GAP] = BG
            out[y + GAP // 2 - 1:y + GAP // 2 + 1] = (205, 190, 165)
    return out

def S_pola(sc, t, a, b, under=None):
    tl = t - sc['t0']; u = (t - a) / (b - a)
    key = ('pbg', sc['bg'])
    if key not in _cards:
        _cards[key] = (fill(sc['bg'], W, H, .5, .5, 1.12), blur_bg(sc['bg'], 0.6))
    sharp, bl = _cards[key]
    k = eout((tl - sc['times'][0] * BEAT + 0.1) / 0.6)
    f = bl if k >= 1 else cv2.addWeighted(sharp, 1 - k, bl, k, 0)
    out = zoomwarp(f, 1.0 + 0.05 * u)
    for j, (n, fx, fy, asp, px, py, ang, sz) in enumerate(sc['cards']):
        v = (tl - sc['times'][j] * BEAT) / 0.38
        if v <= 0: continue
        e = eout(v)
        c = card(n, fx, fy, asp, sz)
        drift = (tl - sc['times'][j] * BEAT) * (10 + 6 * j)
        sgn = 1 if j % 2 else -1
        paste_rgba(out, c, px + sgn * 120 * (1 - e), py - drift + 160 * (1 - e),
                   1.0 + 0.45 * (1 - e), ang + sgn * 14 * (1 - e), min(1, v * 2.5))
    return out

def S_diag(sc, t, a, b):
    tl = t - sc['t0']; u = mot((t - a) / (b - a))
    A = fill(sc['nA'], W, H, lerp(.30, .62, u), .42, 1.10 - 0.05 * u, zmax=1.15)
    B = fill(sc['nB'], W, H, lerp(.70, .35, u), .55, 1.04 + 0.06 * u, zmax=1.15)
    # boundary height at screen centre (y grows downwards); B is below the line
    y1 = lerp(2300, 1150, eout((tl - 2 * BEAT) / 0.5))
    y1 = lerp(y1, 820, ss((tl - 4 * BEAT) / 0.6))
    y1 = lerp(y1, 980, ss((tl - 6 * BEAT) / 0.9))
    sl = math.tan(math.radians(-13 + 4 * u))
    ya = y1 + sl * (0 - 540); yb = y1 + sl * (W - 540)
    poly = np.array([[0, ya], [W, yb], [W, H + 600], [0, H + 600]], np.int32)
    m = np.zeros((H, W), np.uint8); cv2.fillConvexPoly(m, poly, 255)
    out = cv2.copyTo(B, m, A)
    if ya < H + 40 or yb < H + 40:
        p0 = (0, int(ya)); p1 = (W, int(yb))
        cv2.line(out, (0, int(ya) + 7), (W, int(yb) + 7), (10, 8, 8), 14, cv2.LINE_AA)
        cv2.line(out, p0, p1, (232, 220, 198), 7, cv2.LINE_AA)
    return out

def S_split2(sc, t, a, b):
    tl = t - sc['t0']; u = mot((t - a) / (b - a))
    v = (tl - 2 * BEAT) / 0.55
    ph = 950
    y = int(H - ph * eout(v)) if v > 0 else H
    top = max(y - 9, 2)
    out = np.empty((H, W, 3), np.uint8)
    out[:top] = fill(sc['nA'], W, top, lerp(.25, .55, u), lerp(.40, .62, eout(v)), 1.06 - 0.04 * u, zmax=1.15, bwh=(W, H))
    if v > 0:
        panel = fill(sc['nB'], W, ph, lerp(.75, .35, u), .45, 1.06, zmax=1.15)
        if y < H:
            out[y - 9:y] = BG; out[y - 6:y - 3] = (226, 212, 188)
            out[y:] = panel[:H - y]
    return out

GRID = None
def S_grid(sc, t, a, b, under):
    tl = t - sc['t0']; u = (t - a) / (b - a)
    m, g = 10, 10
    cw, ch = (W - 2 * m - 2 * g) // 3, (H - 2 * m - 3 * g) // 4
    if tl < 2 * BEAT:
        out = cv2.addWeighted(under(t), 1 - 0.85 * eout(tl / (1.5 * BEAT)), np.full((H, W, 3), BG, np.uint8),
                              0.85 * eout(tl / (1.5 * BEAT)), 0)
    else:
        out = np.empty((H, W, 3), np.uint8); out[:] = BG
    order = sc['order']
    for k, idx in enumerate(order):
        n, fx, fy = sc['cells'][idx]
        v = (tl - k * BEAT / 2) / 0.22
        if v <= 0: continue
        r, c = divmod(idx, 3)
        x, y = m + c * (cw + g), m + r * (ch + g)
        e = eout(v)
        pan = (tl - k * BEAT / 2) * 0.05
        panel = fill(n, cw, ch, fx, clamp(fy + pan * 0.4), 1.12 - 0.04 * min(pan * 4, 1), zmax=1.2)
        if e < 1:
            dy = int(40 * (1 - e))
            roi = out[y:y + ch, x:x + cw]
            p = np.empty_like(panel); p[:dy] = roi[:dy]; p[dy:] = panel[:ch - dy]
            # pop-in: brighten briefly
            out[y:y + ch, x:x + cw] = cv2.addWeighted(roi, 1 - e, p, e, 0)
        else:
            out[y:y + ch, x:x + cw] = panel
        fl = 1 - clamp((tl - k * BEAT / 2) / 0.25)
        if fl > 0:
            out[y:y + ch, x:x + cw] = cv2.add(out[y:y + ch, x:x + cw], (int(60 * fl),) * 3 + (0,))
    # push into the target cell during the last two beats
    v = (tl - 6 * BEAT) / (2 * BEAT)
    if v > 0:
        r, c = divmod(sc['target'], 3)
        tx, ty = m + c * (cw + g) + cw / 2, m + r * (ch + g) + ch / 2
        vv = ein(v) * 0.85 + 0.15 * v
        s = 1 + (H / ch * 1.02 - 1) * vv
        dx = lerp(tx, W / 2, vv); dy = lerp(ty, H / 2, vv)
        M = np.float32([[s, 0, dx - s * tx], [0, s, dy - s * ty]])
        out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=BG)
    return out

_strip = {}
def film_strip(names, fr_w=440, fr_h=330):
    key = tuple(names)
    if key in _strip: return _strip[key]
    side = 40; pitch = fr_h + 36
    sw = fr_w + 2 * side; sh = pitch * len(names) + 36
    s = np.zeros((sh, sw, 4), np.uint8); s[..., :3] = (22, 19, 17); s[..., 3] = 255
    for k, (n, fx, fy) in enumerate(names):
        y = 36 + k * pitch
        s[y:y + fr_h, side:side + fr_w, :3] = fill(n, fr_w, fr_h, fx, fy, 1.0, zmax=1.0)
    # sprocket holes: transparent rounded rectangles
    holes = np.zeros((sh, sw), np.uint8)
    for y in range(10, sh - 20, 30):
        for x in (12, sw - 12 - 16):
            cv2.rectangle(holes, (x, y), (x + 16, y + 14), 255, -1)
    holes = cv2.GaussianBlur(holes, (3, 3), 0)
    s[..., 3] = 255 - holes
    s[..., :3][holes > 128] = 0
    # faint edge print
    _strip[key] = s
    return s

def S_film(sc, t, a, b, under):
    tl = t - sc['t0']; u = (t - a) / (b - a)
    key = ('fbg', sc['bg'])
    if key not in _cards: _cards[key] = blur_bg(sc['bg'], 0.42)
    k = eout(tl / (0.9 * BEAT))
    bgz = zoomwarp(_cards[key], 1.0 + 0.04 * u)
    out = bgz if k >= 1 else cv2.addWeighted(under(t), 1 - k, bgz, k, 0)
    for j, st in enumerate(sc['strips']):
        S = film_strip(st['names'])
        sh = S.shape[0]
        enter = (1 - eout((tl - j * BEAT * 0.5) / 0.9)) * 2400 * st['dir']
        y = st['y0'] + st['dir'] * (-st['speed'] * tl) + enter
        paste_rgba(out, S, st['x'], y, st['scale'], st['ang'], 1.0)
    return out

def S_cols(sc, t, a, b, under):
    tl = t - sc['t0']; u = (t - a) / (b - a)
    out = under(t)
    g = 10; cw = (W - 2 * g) // 3
    k = eout(tl / BEAT)
    for j, (n, fx, f0, f1) in enumerate(sc['items']):
        v = (tl - j * BEAT * 0.5) / 0.45
        if v <= 0: continue
        d = 1 if j % 2 == 0 else -1
        dy = int(d * -H * (1 - eout(v)))
        if abs(dy) >= H: continue
        panel = fill(n, cw + (W - 3 * cw - 2 * g if j == 2 else 0), H, fx, lerp(f0, f1, mot(u)), 1.05, zmax=1.1)
        x = j * (cw + g)
        pw = panel.shape[1]
        if dy >= 0: out[dy:, x:x + pw] = panel[:H - dy]
        else: out[:H + dy, x:x + pw] = panel[-dy:]
        if j < 2 and v > 0.3: out[:, x + pw:x + pw + g] = BG
    return out

_endc = {}
def S_end(sc, t, a, b):
    tl = t - sc['t0']; u = mot((t - a) / (END - a))
    bw = fill('cover_bw', W, H, lerp(.42, .55, u), .5, lerp(1.04, 1.12, u), zmax=1.2)
    tc = 144.0
    if t < tc: return bw
    v = (t - tc) / 0.9
    col = fill('cover_official', W, H, lerp(.50, .42, ss((t - tc) / 6)), .5, lerp(1.10, 1.02, ss((t - tc) / 6)), zmax=1.2)
    gray = cv2.cvtColor(cv2.cvtColor(col, cv2.COLOR_RGB2GRAY), cv2.COLOR_GRAY2RGB)
    sat = ss((t - 144.6) / 1.5)
    c = gray if sat <= 0 else (col if sat >= 1 else cv2.addWeighted(gray, 1 - sat, col, sat, 0))
    if v >= 1: return c
    return cv2.addWeighted(bw, 1 - ss(v), c, ss(v), 0)

# ---------------------------------------------------------------- timeline
B_ = lambda x: x * BAR
SC = []
def add(start_bar, kind, tr='x', d=0.5, **kw):
    kw.update(kind=kind, t0=B_(start_bar) if start_bar is not None else 0., tr=tr, d=d); SC.append(kw)

add(0, 'gem')
# A1 - 9A (warm sunset)
add(1, 'full', 'flash', 0.3, n='N9A_girl', p=(.10, .45, 1.10, .62, .42, 1.02))
add(3, 'full', 'x', 0.55, n='9A_girl', p=(.30, .60, 1.00, .55, .40, 1.07))
add(4, 'full', 'x', 0.55, n='9A_boy', p=(.65, .55, 1.07, .40, .35, 1.00))
add(5, 'full', 'x', 0.55, n='N9A_girl', p=(.92, .10, 1.55, .80, .22, 1.38), zmax=1.5)         # the photos on the wall
add(6, 'full', 'x', 0.6, n='N9A_girl_port', p=(.50, .78, 1.12, .50, .10, 1.02))      # tilt up to "9A"
# A2 - 10A
add(8, 'full', 'leak', 0.6, n='N10A_guitar', p=(.15, .50, 1.00, .55, .45, 1.07))
add(10, 'full', 'x', 0.5, n='10A_boy', p=(.70, .40, 1.07, .40, .60, 1.00))
add(11, 'full', 'x', 0.5, n='10A_guitar', p=(.35, .70, 1.00, .60, .30, 1.06))
add(12, 'full', 'x', 0.55, n='N10A_port', p=(.50, .95, 1.15, .50, .05, 1.03))        # up to "10A" at the lyric
# B1 - 11A collages
add(14, 'strips', 'over', 0, items=[('11A_chair', .45, .75), ('11A_girl', .50, .68), ('N11A_port', .62, .88)],
    fy=[.55, .50, .70])
add(16, 'pola', 'flash', 0.25, bg='11A_chair', times=[1, 3, 5],
    cards=[('N11A_boy_port', .5, .55, 0.82, 330, 560, -7, 560), ('11A_girl', .5, .5, 1.0, 760, 860, 6, 540),
           ('N11A_box', .30, .5, 1.25, 430, 1180, -3, 560)])
add(18, 'diag', 'cut', 0, nA='N11A_port', nB='N11A_box')
add(20, 'full', 'x', 0.45, n='N11A_boy_port', p=(.50, .20, 1.14, .50, .55, 1.02), r0=-1.2, r1=0.6)
# A3 - 12A + solo
add(22, 'full', 'leak', 0.6, n='N12A_back', p=(.05, .50, 1.06, .55, .45, 1.00))
add(24, 'split2', 'x', 0.5, nA='12A_boy_back', nB='N12A_boy')
add(26, 'full', 'x', 0.6, n='N12A_port', p=(.50, .80, 1.02, .50, .25, 1.14))
# B2 - instrumental collages
add(28, 'grid', 'over', 0, target=4, order=[0, 7, 2, 9, 5, 10, 1, 11, 3, 8, 6, 4],
    cells=[('9A_boy', .5, .6), ('10A_guitar', .5, .6), ('11A_girl', .5, .6), ('9A_girl', .5, .6),
           ('cover_80s', .5, .5), ('10A_boy', .5, .6), ('11A_chair', .5, .6), ('12A_boy_back', .5, .6),
           ('N12A_port', .5, .5), ('N10A_port', .5, .5), ('N11A_port', .5, .5), ('N9A_girl_port', .5, .5)])
add(30, 'full', 'cut', 0, n='cover_80s', p=(.50, .40, 1.28, .48, .55, 1.12), zmax=1.3, pulse=0.035)
add(31, 'film', 'over', 0, bg='cover_80s', strips=[
    dict(names=[('N9A_girl', .6, .4), ('9A_boy', .5, .5), ('9A_girl', .5, .5), ('N10A_guitar', .5, .5),
                ('10A_boy', .5, .5), ('N11A_box', .4, .5), ('11A_girl', .5, .5), ('N12A_boy', .5, .5),
                ('cover_sepia', .5, .5)], x=330, y0=1620, speed=180, dir=1, ang=-5, scale=1.0),
    dict(names=[('N12A_back', .4, .5), ('12A_boy_back', .5, .5), ('N11A_port', .5, .55), ('10A_guitar', .5, .5),
                ('N10A_port', .5, .6), ('N9A_girl_port', .5, .6), ('cover_80s', .5, .5), ('N11A_boy_port', .5, .5),
                ('N12A_port', .5, .6)], x=790, y0=500, speed=120, dir=-1, ang=4, scale=0.86)])
add(33, 'pola', 'flash', 0.3, bg='cover_sepia', times=[0.5, 1.5, 2.5, 3.5],
    cards=[('N9A_girl_port', .5, .55, 0.85, 320, 520, -8, 470), ('N10A_port', .5, .55, 0.85, 770, 640, 7, 470),
           ('N11A_boy_port', .5, .55, 0.85, 340, 1180, 5, 470), ('N12A_port', .5, .5, 0.85, 740, 1290, -6, 490)])
add(34.5, 'cols', 'over', 0, items=[('N9A_bw_land', .45, .3, .7), ('10A_bw_girl', .5, .7, .3), ('N9A_bw_port', .5, .3, .7)])
# A4 - black & white memory
add(36, 'full', 'leak', 0.8, n='12A_bw_guitar', p=(.30, .70, 1.08, .65, .40, 1.00))
add(37.5, 'full', 'x', 0.8, n='N9A_bw_port', p=(.50, .25, 1.12, .50, .70, 1.02))
add(38.5, 'full', 'x', 0.8, n='10A_bw_girl', p=(.40, .60, 1.00, .60, .40, 1.06))
add(39.25, 'full', 'x', 0.8, n='N10A_bw_girl_port', p=(.50, .80, 1.04, .50, .35, 1.12))
add(40, 'full', 'x', 0.8, n='N9A_bw_land', p=(.20, .55, 1.02, .70, .45, 1.08))
add(41, 'end', 'x', 0.8)
T = [s['t0'] for s in SC] + [END + 1]

def scene(i, t):
    sc = SC[i]; k = sc['kind']
    a = sc['t0'] - SC[i]['d'] / 2; b = T[i + 1] + (SC[i + 1]['d'] / 2 if i + 1 < len(SC) else 0)
    under = lambda tt: scene(i - 1, tt)
    if k == 'gem': return gem_scene(t)
    if k == 'full': return S_full(sc, t, a, b)
    if k == 'strips': return S_strips(sc, t, a, b, under)
    if k == 'pola': return S_pola(sc, t, a, b, under)
    if k == 'diag': return S_diag(sc, t, a, b)
    if k == 'split2': return S_split2(sc, t, a, b)
    if k == 'grid': return S_grid(sc, t, a, b, under)
    if k == 'film': return S_film(sc, t, a, b, under)
    if k == 'cols': return S_cols(sc, t, a, b, under)
    if k == 'end': return S_end(sc, t, a, b)
    raise ValueError(k)

def compose(t):
    i = max(j for j in range(len(SC)) if T[j] <= t)
    # dissolve windows (centred on the boundary)
    if i + 1 < len(SC) and SC[i + 1]['tr'] in ('x', 'leak', 'flash') and t > T[i + 1] - SC[i + 1]['d'] / 2:
        d = SC[i + 1]['d']; w = ss((t - (T[i + 1] - d / 2)) / d)
        return cv2.addWeighted(scene(i, t), 1 - w, scene(i + 1, t), w, 0)
    if i > 0 and SC[i]['tr'] in ('x', 'leak', 'flash') and t < T[i] + SC[i]['d'] / 2:
        d = SC[i]['d']; w = ss((t - (T[i] - d / 2)) / d)
        return cv2.addWeighted(scene(i - 1, t), 1 - w, scene(i, t), w, 0)
    return scene(i, t)

# ---------------------------------------------------------------- audio-driven accents
def beat_strengths():
    a = subprocess.run(['ffmpeg', '-v', 'error', '-i', AUDIO, '-ac', '1', '-ar', '22050', '-f', 'f32le', '-'],
                       capture_output=True).stdout
    x = np.frombuffer(a, np.float32); sr = 22050; hop = 512; n = 2048
    fr = np.lib.stride_tricks.sliding_window_view(x, n)[::hop] * np.hanning(n)
    S = np.log1p(10 * np.abs(np.fft.rfft(fr, axis=1))[:, :14])
    lf = np.r_[0, np.maximum(S[1:] - S[:-1], 0).sum(1)]
    tt = np.arange(len(lf)) * hop / sr + n / 2 / sr
    nb = int(END / BEAT) + 1; out = np.zeros(nb)
    for k in range(nb):
        m = (tt > k * BEAT - 0.07) & (tt < k * BEAT + 0.09)
        out[k] = lf[m].max() if m.any() else 0
    return np.clip(out / np.percentile(out, 92), 0, 1.2)
BS = beat_strengths()

B1 = (B_(14), B_(22)); B2 = (B_(28), B_(36))
def in_(t, r): return r[0] <= t < r[1]
FLASH = [(B_(1), .40, .35), (B_(14), .30, .35), (B_(16), .22, .3), (B_(28), .30, .35), (B_(30), .55, .4),
         (B_(33), .25, .3), (B_(36), .22, .6), (B_(18), .18, .3)]
LEAKS = [(B_(1), .42, 1.1), (B_(8), .45, 1.6), (B_(22), .5, 1.8), (B_(28), .35, 1.2), (B_(30), .45, 1.2),
         (B_(36), .35, 2.0), (145.4, .55, 2.6)]
SHAKE = [(B_(14), 10), (B_(28), 8)] + [(B_(16) + k * BEAT + 0.3, 7) for k in (1, 3, 5)] + \
        [(B_(33) + k * BEAT + 0.3, 6) for k in (0.5, 1.5, 2.5, 3.5)] + [(B_(18) + 2 * BEAT + 0.35, 6)]

def camera(t):
    z = 1.0; dx = dy = 0.
    if in_(t, B1) or in_(t, B2):
        kb = int(round(t / BEAT)); tb = kb * BEAT
        if t >= tb:
            amp = 0.010 + (0.012 if kb % 4 == 0 else 0)
            for sc in SC:
                if sc['t0'] <= t < sc['t0'] + BAR + 0.01 and sc.get('pulse'): amp = sc['pulse'] * (1.3 if kb % 4 == 0 else 0.7)
            z += amp * BS[min(kb, len(BS) - 1)] * math.exp(-(t - tb) / 0.16)
    for (ts, a) in SHAKE:
        v = t - ts
        if 0 <= v < 0.35:
            e = a * math.exp(-v / 0.09)
            dx += e * math.sin(v * 71 + ts); dy += e * math.cos(v * 53 + 2 * ts)
    return z, dx, dy

# ---------------------------------------------------------------- grade, leaks, grain, vignette, snow
KG = [(0, (1.05, 1.0, .92), (7, 3, 0), .16), (26.5, (1.05, 1.0, .92), (7, 3, 0), .16),
      (28.4, (1.0, 1.02, .98), (3, 5, 5), .14), (47.0, (1.0, 1.02, .98), (3, 5, 5), .14),
      (48.6, (1.03, .97, 1.04), (6, 0, 9), .22), (74.6, (1.03, .97, 1.04), (6, 0, 9), .22),
      (76.2, (1.07, .99, .89), (9, 4, 0), .18), (95.4, (1.07, .99, .89), (9, 4, 0), .18),
      (96.4, (1.03, .98, 1.03), (4, 0, 7), .28), (122.6, (1.03, .98, 1.03), (4, 0, 7), .28),
      (124.0, (.97, 1.0, 1.04), (3, 5, 9), .16), (144.6, (.97, 1.0, 1.04), (3, 5, 9), .16),
      (146.2, (1.05, 1.0, .94), (6, 3, 0), .16), (160, (1.05, 1.0, .94), (6, 3, 0), .16)]
XR = np.arange(256, dtype=np.float32) / 255
def grade_lut(t, flash):
    for (ta, ga, la, ca), (tb, gb, lb, cb) in zip(KG, KG[1:]):
        if ta <= t <= tb: u = ss((t - ta) / (tb - ta)); break
    lut = np.empty((1, 256, 3), np.uint8)
    c = lerp(ca, cb, u)
    for ch in range(3):
        g = lerp(ga[ch], gb[ch], u); l = lerp(la[ch], lb[ch], u) / 255
        y = np.clip(l + (1 - l) * XR * g, 0, 1)
        y = (1 - c) * y + c * y * y * (3 - 2 * y)
        y = y + flash * (1 - y) * 0.85
        lut[0, :, ch] = np.clip(y * 255 + 0.5, 0, 255).astype(np.uint8)
    return lut

rng = np.random.default_rng(7)
def _mk_grain():
    out = []
    for k in range(8):
        n = cv2.GaussianBlur(rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32), (0, 0), 1.0)
        n = cv2.resize(n, (W, H), interpolation=cv2.INTER_LINEAR); n *= 2.2 / n.std()   # light grain (bitrate-friendly)
        p = np.clip(n, 0, 255).astype(np.uint8); q = np.clip(-n, 0, 255).astype(np.uint8)
        out.append((cv2.merge([p, p, p]), cv2.merge([q, q, q])))
    return out
GRAIN = _mk_grain()
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
r2 = ((xx - W / 2) / (W * 0.62)) ** 2 + ((yy - H * 0.46) / (H * 0.60)) ** 2
VIG = cv2.merge([np.clip(255 * (1 - 0.30 * np.clip(r2 - 0.25, 0, 2) ** 1.1), 0, 255).astype(np.uint8)] * 3)
del yy, xx, r2
# light-leak texture at quarter resolution (warm blobs)
LW, LH = W // 4, H // 4
def _mk_leak():
    tex = np.zeros((LH * 2, LW * 2, 3), np.float32)
    r = np.random.default_rng(3)
    for _ in range(9):
        cx, cy = r.uniform(0, LW * 2), r.uniform(0, LH * 2); rad = r.uniform(40, 120)
        col = [(255, 150, 60), (255, 90, 50), (255, 200, 110), (240, 110, 140)][r.integers(4)]
        blob = np.zeros_like(tex); cv2.circle(blob, (int(cx), int(cy)), int(rad), col, -1)
        tex += cv2.GaussianBlur(blob, (0, 0), rad * 0.6) * r.uniform(0.5, 1.0)
    tex = tex / tex.max() * 255
    return np.clip(tex, 0, 255).astype(np.uint8)
LEAK = _mk_leak()
def leak_amt(t):
    a = 0.
    for ts, s, d in LEAKS:
        v = (t - ts) / d
        if -0.25 < v < 1: a = max(a, s * (math.exp(-((v + 0.0) / 0.12) ** 2) if v < 0 else (1 - v) ** 1.6))
    if 86 < t < 96: a = max(a, 0.16 * math.sin(math.pi * (t - 86) / 10))   # sax: slow drifting glow
    if 3.5 < t < 26: a = max(a, 0.07)
    return a
def leak_layer(t):
    ox = (math.sin(t * 0.23) * 0.5 + 0.5) * LW; oy = (math.cos(t * 0.17) * 0.5 + 0.5) * LH
    M = np.float32([[1, 0, -ox], [0, 1, -oy]])
    q = cv2.warpAffine(LEAK, M, (LW, LH), borderMode=cv2.BORDER_REFLECT)
    return cv2.resize(q, (W, H), interpolation=cv2.INTER_LINEAR)
# snow for the last verse
SR = np.random.default_rng(11); NF = 150
SN = dict(x=SR.uniform(0, LW, NF), y=SR.uniform(0, LH + 20, NF), d=SR.uniform(0.25, 1.0, NF) ** 1.6,
          ph=SR.uniform(0, 6.28, NF))
def snow_amt(t):
    return ss((t - 133.0) / 4.0) * (1 - ss((t - 145.2) / 1.6))
def snow_layer(t, amt):
    lay = np.zeros((LH, LW), np.uint8)
    tt = t - 128
    for k in range(NF):
        d = SN['d'][k]
        y = (SN['y'][k] + tt * (6 + 22 * d)) % (LH + 20) - 10
        x = (SN['x'][k] + 4 * math.sin(tt * 0.7 + SN['ph'][k]) * d + tt * 2) % LW
        rad = 0.6 + 2.2 * d
        cv2.circle(lay, (int(x * 4), int(y * 4)), int(rad * 4), int(225 * (0.4 + 0.6 * d) * amt), -1, cv2.LINE_AA, 2)
    lay = cv2.GaussianBlur(lay, (0, 0), 0.9)
    big = cv2.resize(lay, (W, H), interpolation=cv2.INTER_LINEAR)
    return cv2.merge([big, big, big])

def frame_at(t):
    f = compose(t)
    z, dx, dy = camera(t)
    if abs(z - 1) > 0.0015 or abs(dx) > 0.3 or abs(dy) > 0.3:
        f = zoomwarp(f, max(z, 1.0) + (0.012 if (abs(dx) + abs(dy)) > 0.3 else 0), dx, dy)
    fl = 0.
    for ts, s, d in FLASH:
        v = t - ts
        if 0 <= v < d * 3: fl = max(fl, s * math.exp(-v / d * 2.2))
        elif -0.06 < v < 0: fl = max(fl, s * (1 + v / 0.06))
    f = cv2.LUT(f, grade_lut(t, fl))
    la = leak_amt(t)
    if la > 0.01: f = cv2.addWeighted(f, 1.0, leak_layer(t), la, 0)
    sa = snow_amt(t)
    if sa > 0.01: f = cv2.add(f, snow_layer(t, sa))
    f = cv2.multiply(f, VIG, scale=1 / 255)
    p, q = GRAIN[(int(round(t * FPS)) // 2) % len(GRAIN)]   # grain refreshes at 15 Hz
    f = cv2.subtract(cv2.add(f, p), q)
    return f

def render_idx(k):
    return frame_at(k / FPS).tobytes()

if __name__ == '__main__':
    if sys.argv[1] == 'stills':
        os.makedirs('/tmp/op/st', exist_ok=True)
        for t in map(float, sys.argv[2:]):
            Image.fromarray(frame_at(t)).save(f'/tmp/op/st/s_{t:07.2f}.jpg', quality=88)
        sys.exit()
    import multiprocessing as mp
    NFR = int(round(END * FPS))
    # warm caches in the parent so that forked workers share them
    for t in np.arange(0, END, BEAT * 2): frame_at(float(t))
    tmp = '/home/claude/video/opus_tmp.mp4'
    cmd = ['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
           '-i', AUDIO,
           '-vf', f'fade=t=in:st=0:d=0.35,fade=t=out:st={END - 2.2:.2f}:d=2.2,ass=caps_v_en.ass,format=yuv420p',
           '-af', f'afade=t=out:st={END - 1.5:.2f}:d=1.5', '-t', str(END), '-map', '0:v', '-map', '1:a',
           '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-c:a', 'aac', '-b:a', '256k',
           '-movflags', '+faststart', tmp]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    import time; t0 = time.time()
    with mp.get_context('fork').Pool(2) as pool:
        for k, buf in enumerate(pool.imap(render_idx, range(NFR), chunksize=6)):
            p.stdin.write(buf)
            if k % 600 == 0: print(k, round(time.time() - t0, 1), flush=True)
    p.stdin.close(); rc = p.wait(); print('exit', rc, round(time.time() - t0, 1))
    if rc == 0:
        os.replace(tmp, '/home/claude/Old Class (12A) - vertical (Opus).mp4')
