"""
Gest efekat za Google Meet (preko OBS Virtual Camera).

Kamera -> MediaPipe prati ruku -> na V znak postajes "anime" (ili drugi stil)
-> slika ide u virtuelnu kameru koju biras u Meetu.

Gestovi:
  V znak (drzi ~1s)       -> pretvaras se u efekat (krug se siri iz ruke)
  pesnica (drzi ~1s)      -> gasi efekat, vraca te u normalu
  palac gore (drzi ~1s)   -> sledeci stil

Tasteri u prozoru za pregled:
  q izlaz | s sledeci stil | c obrisi | f ceo kadar | h HUD | m ogledalo
"""

import argparse
import glob
import math
import os
import threading
import time
import urllib.request

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = os.path.join(HERE, "models")
HAND_MODEL = os.path.join(MODELS, "hand_landmarker.task")
HAND_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/hand_landmarker/"
    "hand_landmarker/float16/latest/hand_landmarker.task"
)
CLOTHES_MODEL = os.path.join(MODELS, "selfie_multiclass_256x256.tflite")
CLOTHES_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/image_segmenter/"
    "selfie_multiclass_256x256/float32/latest/selfie_multiclass_256x256.tflite"
)
FACE_MODEL = os.path.join(MODELS, "face_landmarker.task")
FACE_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/face_landmarker/"
    "face_landmarker/float16/latest/face_landmarker.task"
)
SEG_MODEL = os.path.join(MODELS, "selfie_segmenter_landscape.tflite")
SEG_MODEL_URL = (
    "https://storage.googleapis.com/mediapipe-models/image_segmenter/"
    "selfie_segmenter_landscape/float16/latest/selfie_segmenter_landscape.tflite"
)


# ----------------------------------------------------------------------------
# Stilovi (efekti)
# ----------------------------------------------------------------------------

def style_cartoon(bgr):
    """Brzi "anime/crtani" izgled bez AI modela: glatke boje + tamne konture."""
    h, w = bgr.shape[:2]
    small = cv2.resize(bgr, (w // 2, h // 2))
    for _ in range(2):
        small = cv2.bilateralFilter(small, 9, 60, 60)
    # posterizacija boja
    small = (small // 24) * 24 + 12
    # malo jace boje
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[..., 1] = np.clip(hsv[..., 1] * 1.35, 0, 255)
    hsv[..., 2] = np.clip(hsv[..., 2] * 1.08, 0, 255)
    small = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)
    color = cv2.resize(small, (w, h))
    gray = cv2.medianBlur(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), 7)
    edges = cv2.adaptiveThreshold(
        gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 4
    )
    return cv2.bitwise_and(color, color, mask=edges)


def style_sketch(bgr):
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    inv = 255 - gray
    blur = cv2.GaussianBlur(inv, (21, 21), 0)
    sketch = cv2.divide(gray, 255 - blur, scale=256)
    return cv2.cvtColor(sketch, cv2.COLOR_GRAY2BGR)


def style_thermal(bgr):
    gray = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
    gray = cv2.equalizeHist(gray)
    return cv2.applyColorMap(gray, cv2.COLORMAP_INFERNO)


def style_hologram(bgr):
    h, w = bgr.shape[:2]
    g = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255.0
    out = np.zeros_like(bgr, dtype=np.float32)
    out[..., 0] = g * 255  # plava
    out[..., 1] = g * 220  # zelena
    out[..., 2] = g * 60
    lines = (np.arange(h) % 4 < 2).astype(np.float32)[:, None, None]
    out *= 0.65 + 0.35 * lines
    shift = int(4 + 3 * math.sin(time.time() * 7))
    out[..., 2] = np.roll(out[..., 2], shift, axis=1)
    return np.clip(out, 0, 255).astype(np.uint8)


class AnimeGAN:
    """AnimeGAN (v2/v3) ONNX model: pravi anime izgled. Treba .onnx fajl u models/."""

    def __init__(self, path, long_side=512):
        import onnxruntime as ort

        avail = ort.get_available_providers()
        pref = [
            "CUDAExecutionProvider",
            "DmlExecutionProvider",  # Windows, bilo koja graficka
            "CoreMLExecutionProvider",  # Mac
            "CPUExecutionProvider",
        ]
        providers = [p for p in pref if p in avail]
        self.sess = ort.InferenceSession(path, providers=providers)
        inp = self.sess.get_inputs()[0]
        self.name = inp.name
        shape = inp.shape
        self.nchw = len(shape) == 4 and shape[1] == 3
        hw = shape[2:4] if self.nchw else shape[1:3]
        self.fixed = all(isinstance(d, int) and d > 0 for d in hw)
        self.fixed_hw = tuple(hw) if self.fixed else None
        self.long_side = long_side
        self.label = "anime AI (" + os.path.basename(path) + ", " + providers[0] + ")"

    def __call__(self, bgr):
        h, w = bgr.shape[:2]
        if self.fixed:
            th, tw = self.fixed_hw
        else:
            s = self.long_side / max(h, w)
            th = max(32, int(round(h * s / 32)) * 32)
            tw = max(32, int(round(w * s / 32)) * 32)
        img = cv2.cvtColor(cv2.resize(bgr, (tw, th)), cv2.COLOR_BGR2RGB)
        x = img.astype(np.float32) / 127.5 - 1.0
        x = x.transpose(2, 0, 1)[None] if self.nchw else x[None]
        out = self.sess.run(None, {self.name: x})[0][0]
        if self.nchw:
            out = out.transpose(1, 2, 0)
        out = ((out + 1.0) * 127.5).clip(0, 255).astype(np.uint8)
        return cv2.resize(cv2.cvtColor(out, cv2.COLOR_RGB2BGR), (w, h))


def build_styles(anime_size):
    styles = []
    for path in sorted(glob.glob(os.path.join(MODELS, "*.onnx"))):
        try:
            model = AnimeGAN(path, anime_size)
            model(np.zeros((240, 320, 3), np.uint8))  # probni prolaz
            styles.append((model.label, model))
            print("[ok] AI model ucitan:", model.label)
        except Exception as e:  # noqa: BLE001
            print("[!] Ne mogu da ucitam", path, "->", e)
    styles += [
        ("crtani (bez AI)", style_cartoon),
        ("skica", style_sketch),
        ("termovizija", style_thermal),
        ("hologram", style_hologram),
    ]
    return styles


class AsyncStylizer:
    """Racuna stil u pozadini da kamera ostane glatka i kad je AI spor."""

    def __init__(self, styles):
        self.styles = styles
        self.idx = 0
        self._frame = None
        self._result = None
        self._lock = threading.Lock()
        self._event = threading.Event()
        self._stop = False
        self.ms = 0.0
        threading.Thread(target=self._loop, daemon=True).start()

    @property
    def name(self):
        return self.styles[self.idx][0]

    def next(self):
        self.idx = (self.idx + 1) % len(self.styles)
        with self._lock:
            self._result = None

    def submit(self, frame):
        with self._lock:
            self._frame = frame
        self._event.set()

    def result(self):
        with self._lock:
            return self._result

    def stop(self):
        self._stop = True
        self._event.set()

    def _loop(self):
        while not self._stop:
            self._event.wait()
            self._event.clear()
            with self._lock:
                frame, idx = self._frame, self.idx
            if frame is None:
                continue
            t = time.time()
            try:
                out = self.styles[idx][1](frame)
            except Exception as e:  # noqa: BLE001
                print("[!] greska u stilu:", e)
                out = style_cartoon(frame)
            self.ms = (time.time() - t) * 1000
            with self._lock:
                if idx == self.idx:
                    self._result = out


# ----------------------------------------------------------------------------
# Ruka i gestovi
# ----------------------------------------------------------------------------

def ensure_model(path, url, what):
    if os.path.exists(path):
        return
    os.makedirs(MODELS, exist_ok=True)
    print("Preuzimam model za %s (samo prvi put)..." % what)
    urllib.request.urlretrieve(url, path)


class PersonSegmenter:
    """Pravi masku osobe (1 = ti, 0 = pozadina), da efekat ide samo na tebe."""

    def __init__(self):
        from mediapipe.tasks.python import BaseOptions, vision

        ensure_model(SEG_MODEL, SEG_MODEL_URL, "izdvajanje osobe")
        opts = vision.ImageSegmenterOptions(
            base_options=BaseOptions(model_asset_path=SEG_MODEL),
            running_mode=vision.RunningMode.VIDEO,
            output_confidence_masks=True,
            output_category_mask=False,
        )
        self.seg = vision.ImageSegmenter.create_from_options(opts)
        self.t0 = time.time()
        self.prev = None

    def mask(self, bgr, out_size):
        """Vraca masku osobe velicine out_size (w, h), float32 0..1, izglacanu kroz vreme."""
        import mediapipe as mp

        small = cv2.resize(bgr, (256, 144))  # model ionako radi na 256x144
        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
        ts = int((time.time() - self.t0) * 1000)
        res = self.seg.segment_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), ts)
        m = res.confidence_masks[0].numpy_view()[..., 0].astype(np.float32)
        m = cv2.resize(m, out_size)
        # ostrije ivice (model daje mekan prelaz) + smirivanje treperenja izmedju kadrova
        m = np.clip((m - 0.35) / 0.3, 0, 1)
        if self.prev is not None and self.prev.shape == m.shape:
            m = 0.6 * m + 0.4 * self.prev
        self.prev = m
        return m

    def close(self):
        self.seg.close()


class HandTracker:
    def __init__(self):
        from mediapipe.tasks.python import BaseOptions, vision

        ensure_model(HAND_MODEL, HAND_MODEL_URL, "ruku")
        opts = vision.HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=HAND_MODEL),
            running_mode=vision.RunningMode.VIDEO,
            num_hands=2,
            min_hand_detection_confidence=0.6,
            min_hand_presence_confidence=0.5,
            min_tracking_confidence=0.5,
        )
        self.lm = vision.HandLandmarker.create_from_options(opts)
        self.t0 = time.time()

    def detect(self, bgr):
        import mediapipe as mp

        rgb = cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)
        image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
        ts = int((time.time() - self.t0) * 1000)
        res = self.lm.detect_for_video(image, ts)
        h, w = bgr.shape[:2]
        return [
            np.array([[p.x * w, p.y * h] for p in hand], np.float32)
            for hand in (res.hand_landmarks or [])
        ]


def classify(pts):
    """Vraca (gest, velicina_sake). pts = 21 tacaka MediaPipe ruke u pikselima."""
    wrist = pts[0]
    size = float(np.linalg.norm(pts[9] - wrist)) + 1e-6

    def extended(tip, pip):
        return bool(np.linalg.norm(pts[tip] - wrist) > np.linalg.norm(pts[pip] - wrist) * 1.12)

    idx, mid, ring, pinky = (
        extended(8, 6),
        extended(12, 10),
        extended(16, 14),
        extended(20, 18),
    )
    thumb_out = bool(np.linalg.norm(pts[4] - pts[17]) > size * 1.1)
    thumb_up = bool(
        thumb_out and pts[4][1] < pts[3][1] < pts[2][1] and pts[4][1] < pts[5][1] - size * 0.4
    )

    n = idx + mid + ring + pinky
    if n >= 4:
        return "dlan", size
    if idx and mid and not ring and not pinky:
        return "V", size
    if idx and not mid and not ring and not pinky:
        return "prst", size
    if n == 0 and thumb_up:
        return "palac", size
    if n == 0:
        return "pesnica", size
    return "nista", size


class HoldDetector:
    """Gest mora da se drzi neko vreme da bi se aktivirao (da ne okida slucajno)."""

    def __init__(self, hold=0.8, cooldown=1.0):
        self.hold, self.cooldown = hold, cooldown
        self.current, self.since, self.last_fire = None, 0.0, 0.0

    def update(self, gesture, now):
        if gesture != self.current:
            self.current, self.since = gesture, now
        progress = min(1.0, (now - self.since) / self.hold)
        if progress >= 1.0 and now - self.last_fire > self.cooldown:
            self.last_fire = now
            self.since = now + 99  # ne okidaj ponovo dok se gest ne promeni
            return gesture, 1.0
        return None, progress if now >= self.since else 0.0


# ----------------------------------------------------------------------------
# Majica sa logom kompanije
# ----------------------------------------------------------------------------

class ClothesWorker:
    """U pozadini deli kadar na: pozadina, kosa, koza, lice, odeca (MediaPipe multiclass)."""

    def __init__(self):
        from mediapipe.tasks.python import BaseOptions, vision

        ensure_model(CLOTHES_MODEL, CLOTHES_MODEL_URL, "prepoznavanje odece (~16 MB)")
        opts = vision.ImageSegmenterOptions(
            base_options=BaseOptions(model_asset_path=CLOTHES_MODEL),
            output_confidence_masks=True,
            output_category_mask=False,
        )
        self.seg = vision.ImageSegmenter.create_from_options(opts)
        self._frame, self._result = None, None
        self._lock = threading.Lock()
        self._event = threading.Event()
        self._stop = False
        self.ms = 0.0
        threading.Thread(target=self._loop, daemon=True).start()

    def submit(self, frame):
        with self._lock:
            self._frame = frame
        self._event.set()

    def result(self):
        with self._lock:
            return self._result

    def stop(self):
        self._stop = True
        self._event.set()

    def _loop(self):
        import mediapipe as mp

        while not self._stop:
            self._event.wait()
            self._event.clear()
            with self._lock:
                frame = self._frame
            if frame is None or self._stop:
                continue
            t = time.time()
            small = cv2.cvtColor(cv2.resize(frame, (256, 256)), cv2.COLOR_BGR2RGB)
            res = self.seg.segment(mp.Image(image_format=mp.ImageFormat.SRGB, data=small))
            m = [c.numpy_view()[..., 0].astype(np.float32) for c in res.confidence_masks]
            out = {"person": 1.0 - m[0], "face": m[3], "clothes": m[4]}
            self.ms = (time.time() - t) * 1000
            with self._lock:
                self._result = out
        self.seg.close()


def parse_hex(color):
    c = color.strip().lstrip("#")
    if len(c) != 6:
        raise SystemExit("Boja mora biti u obliku #RRGGBB, npr. --boja #1a73e8")
    r, g, b = (int(c[i : i + 2], 16) for i in (0, 2, 4))
    return (b, g, r)


class Majica:
    """Prefarba gornju odecu u boju kompanije i stavi logo na grudi."""

    def __init__(self, logo_path, color_hex=None):
        logo = cv2.imread(logo_path, cv2.IMREAD_UNCHANGED)
        if logo is None:
            raise SystemExit("Ne mogu da otvorim logo: " + logo_path)
        if logo.ndim == 2:
            logo = cv2.cvtColor(logo, cv2.COLOR_GRAY2BGR)
        if logo.shape[2] == 4:
            bgr, alpha = logo[..., :3], logo[..., 3].astype(np.float32) / 255
        else:
            # logo bez providnosti (npr. JPG na beloj podlozi): pozadinu prepoznajemo po boji ugla
            bgr = logo[..., :3]
            corner = bgr[0, 0].astype(np.float32)
            diff = np.abs(bgr.astype(np.float32) - corner).max(axis=2)
            alpha = np.clip((diff - 25) / 40, 0, 1)
        ys, xs = np.where(alpha > 0.1)
        if len(xs) == 0:
            raise SystemExit("Logo je potpuno providan?")
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        self.logo = bgr[y0:y1, x0:x1].astype(np.float32)
        self.alpha = alpha[y0:y1, x0:x1]
        if color_hex:
            self.color = parse_hex(color_hex)
        else:
            # bez zadate boje: tamna majica za svetao logo, bela za tamni (da se logo vidi)
            lum = cv2.cvtColor(self.logo.astype(np.uint8), cv2.COLOR_BGR2GRAY)[self.alpha > 0.5].mean()
            self.color = (32, 32, 32) if lum > 150 else (242, 242, 242)
        sw = np.uint8([[self.color]])
        self.color_lab = cv2.cvtColor(sw, cv2.COLOR_BGR2LAB)[0, 0].astype(np.float32)
        self.pos = None  # izglacano (cx, cy, sirina) loga
        self.lost = 0

    def _place(self, face, w, h):
        """Iz maske lica racuna gde su grudi. face je mala maska (256x256) razvucena na kadar."""
        ys, xs = np.where(face > 0.5)
        if len(xs) < 30:
            self.lost += 1
            if self.lost > 15:
                self.pos = None
            return self.pos
        self.lost = 0
        sx, sy = w / face.shape[1], h / face.shape[0]
        fx0, fx1 = np.percentile(xs, [5, 95]) * sx
        fy0, fy1 = np.percentile(ys, [5, 95]) * sy
        fw, fh = fx1 - fx0, fy1 - fy0
        new = np.array([(fx0 + fx1) / 2, fy1 + fh * 0.95, fw * 1.15], np.float32)
        self.pos = new if self.pos is None else 0.7 * self.pos + 0.3 * new
        self.face_h, self.chin = fh, fy1
        return self.pos

    def apply(self, frame, masks):
        h, w = frame.shape[:2]
        pos = self._place(masks["face"], w, h)
        clothes = cv2.resize(masks["clothes"], (w, h))
        clothes = np.clip((clothes - 0.3) / 0.4, 0, 1)
        if pos is not None:
            # samo gornji deo tela (da pantalone ne promene boju)
            limit = self.chin + self.face_h * 2.3
            rows = np.clip((limit - np.arange(h, dtype=np.float32)) / (self.face_h * 0.4), 0, 1)
            clothes *= rows[:, None]
        if clothes.max() < 0.05:
            return frame

        # prefarbavanje: zadrzimo svetlo i senke (L), boju uzmemo od kompanije (a, b)
        lab = cv2.cvtColor(frame, cv2.COLOR_BGR2LAB).astype(np.float32)
        L = lab[..., 0]
        sel = clothes > 0.5
        mean_l = float(L[sel].mean()) if sel.any() else 128.0
        lab2 = lab.copy()
        lab2[..., 0] = np.clip(self.color_lab[0] + (L - mean_l) * 0.75, 0, 255)
        lab2[..., 1] = self.color_lab[1]
        lab2[..., 2] = self.color_lab[2]
        recolored = cv2.cvtColor(lab2.astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
        a = cv2.GaussianBlur(clothes, (0, 0), 2)[..., None]
        out = frame.astype(np.float32) * (1 - a) + recolored * a

        # logo: prati grudi, sakriva se iza ruke (koja nije odeca), prima senke majice
        if pos is not None:
            cx, cy, lw = pos
            lw = int(max(20, lw))
            lh = int(lw * self.logo.shape[0] / self.logo.shape[1])
            x0, y0 = int(cx - lw / 2), int(cy - lh / 2)
            x1, y1 = x0 + lw, y0 + lh
            cx0, cy0, cx1, cy1 = max(0, x0), max(0, y0), min(w, x1), min(h, y1)
            if cx1 > cx0 and cy1 > cy0:
                lg = cv2.resize(self.logo, (lw, lh))[cy0 - y0 : cy1 - y0, cx0 - x0 : cx1 - x0]
                la = cv2.resize(self.alpha, (lw, lh))[cy0 - y0 : cy1 - y0, cx0 - x0 : cx1 - x0]
                la = la * clothes[cy0:cy1, cx0:cx1]
                shade = np.sqrt(np.clip(L[cy0:cy1, cx0:cx1] / max(mean_l, 1), 0.6, 1.3))
                lg = np.clip(lg * shade[..., None], 0, 255)
                region = out[cy0:cy1, cx0:cx1]
                out[cy0:cy1, cx0:cx1] = region * (1 - la[..., None]) + lg * la[..., None]
        return np.clip(out, 0, 255).astype(np.uint8)


# ----------------------------------------------------------------------------
# Kacket na glavi
# ----------------------------------------------------------------------------

class OneEuro:
    """Filter koji smiruje drhtanje kad mirujes, a brzo prati kad se pomeris."""

    def __init__(self, min_cutoff=1.2, beta=0.02, d_cutoff=1.0):
        self.min_cutoff, self.beta, self.d_cutoff = min_cutoff, beta, d_cutoff
        self.x = self.dx = self.t = None

    @staticmethod
    def _a(cutoff, dt):
        r = 2 * math.pi * cutoff * dt
        return r / (r + 1)

    def __call__(self, x, t):
        if self.x is None:
            self.x, self.dx, self.t = x, 0.0, t
            return x
        dt = max(1e-3, t - self.t)
        self.t = t
        dx = (x - self.x) / dt
        self.dx += self._a(self.d_cutoff, dt) * (dx - self.dx)
        cutoff = self.min_cutoff + self.beta * abs(self.dx)
        self.x += self._a(cutoff, dt) * (x - self.x)
        return self.x


class Kacket:
    """Neprovidan kacket koji sedi na glavi i prati je (MediaPipe Face Landmarker)."""

    # tacke na slici kacketa (udeo sirine/visine): gde ide celo, i sirina "kupole"
    ANCHOR = (0.48, 0.63)  # sredina prednjeg dela, iznad stita, gde kacket dodiruje celo
    CROWN_W = 0.80  # sirina kupole (bez stita) kao udeo sirine slike
    LOGO_CENTER = (0.535, 0.37)
    LOGO_W = 0.29
    LOGO_ANGLE = -4.0

    def __init__(self, cap_path, logo_path=None):
        from mediapipe.tasks.python import BaseOptions, vision

        cap = cv2.imread(cap_path, cv2.IMREAD_UNCHANGED)
        if cap is None or cap.ndim != 3 or cap.shape[2] != 4:
            raise SystemExit("Kacket mora biti PNG sa providnom pozadinom: " + cap_path)
        self.img = self._put_logo(cap, logo_path, mirror=False) if logo_path else cap
        flipped = cv2.flip(cap, 1)  # kacket okrenut na drugu stranu, logo i dalje citljiv
        self.flipped = self._put_logo(flipped, logo_path, mirror=True) if logo_path else flipped
        ensure_model(FACE_MODEL, FACE_MODEL_URL, "lice")
        opts = vision.FaceLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=FACE_MODEL),
            running_mode=vision.RunningMode.VIDEO,
            num_faces=1,
        )
        self.fl = vision.FaceLandmarker.create_from_options(opts)
        self.t0 = time.time()
        self.filters = [OneEuro(), OneEuro(), OneEuro(beta=0.01), OneEuro(min_cutoff=0.8, beta=0.05)]
        self.pose = None
        self.last_seen = 0.0
        self.facing_right = True
        self.state, self.state_t = "off", 0.0  # off / in / on / out

    def _put_logo(self, cap, logo_path, mirror):
        logo = cv2.imread(logo_path, cv2.IMREAD_UNCHANGED)
        if logo is None:
            return cap
        if logo.shape[2] == 3:
            logo = np.dstack([logo, np.full(logo.shape[:2], 255, np.uint8)])
        ch, cw = cap.shape[:2]
        lw = int(cw * self.LOGO_W)
        lh = int(lw * logo.shape[0] / logo.shape[1])
        logo = cv2.resize(logo, (lw, lh), interpolation=cv2.INTER_AREA)
        fx = 1 - self.LOGO_CENTER[0] if mirror else self.LOGO_CENTER[0]
        cx, cy = cw * fx, ch * self.LOGO_CENTER[1]
        angle = -self.LOGO_ANGLE if mirror else self.LOGO_ANGLE
        m = cv2.getRotationMatrix2D((lw / 2, lh / 2), angle, 1.0)
        m[0, 2] += cx - lw / 2
        m[1, 2] += cy - lh / 2
        warped = cv2.warpAffine(logo, m, (cw, ch), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        a = (warped[..., 3:].astype(np.float32) / 255) * (cap[..., 3:].astype(np.float32) / 255) * 0.95
        out = cap.copy()
        out[..., :3] = (cap[..., :3] * (1 - a) + warped[..., :3] * a).astype(np.uint8)
        return out

    # --- stanje: V stavlja, pesnica skida
    def put_on(self, now):
        if self.state in ("off", "out"):
            self.state, self.state_t = "in", now

    def take_off(self, now):
        if self.state in ("on", "in"):
            self.state, self.state_t = "out", now

    @property
    def needs_face(self):
        return self.state != "off"

    def track(self, frame, now):
        import mediapipe as mp

        h, w = frame.shape[:2]
        rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        ts = int((now - self.t0) * 1000)
        res = self.fl.detect_for_video(mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb), ts)
        if not res.face_landmarks:
            return
        lm = res.face_landmarks[0]

        def P(i):
            return np.array([lm[i].x * w, lm[i].y * h], np.float32)

        top, brow, nose, chin = P(10), P(9), P(1), P(152)
        left, right = P(234), P(454)
        eye_l, eye_r = P(33), P(263)
        face_w = float(np.linalg.norm(right - left))
        angle = math.degrees(math.atan2(eye_r[1] - eye_l[1], eye_r[0] - eye_l[0]))
        band = top + (brow - top) * 0.15  # malo ispod vrha cela
        # u koju stranu gledas (za stranu stita), sa histerezom da ne treperi
        r = float((nose[0] - (left[0] + right[0]) / 2) / max(face_w, 1))
        if r > 0.06:
            self.facing_right = True
        elif r < -0.06:
            self.facing_right = False
        vals = [band[0], band[1], face_w, angle]
        self.pose = [f(v, now) for f, v in zip(self.filters, vals)]
        self.last_seen = now

    def draw(self, frame, now):
        if self.state == "off" or self.pose is None:
            if self.state == "out" and now - self.state_t > 0.6:
                self.state = "off"
            return frame
        if now - self.last_seen > 0.8:  # lice se ne vidi: sakrij kacket
            return frame
        k = min(1.0, (now - self.state_t) / 0.5)
        ease = 1 - (1 - k) ** 3
        if self.state == "in":
            drop, opacity = 1 - ease, ease
            if k >= 1.0:
                self.state = "on"
        elif self.state == "out":
            drop, opacity = -ease, 1 - ease
            if k >= 1.0:
                self.state = "off"
                return frame
        else:
            drop, opacity = 0.0, 1.0

        bx, by, face_w, angle = self.pose
        img = self.img if self.facing_right else self.flipped
        ch, cw = img.shape[:2]
        ax = cw * (self.ANCHOR[0] if self.facing_right else 1 - self.ANCHOR[0])
        ay = ch * self.ANCHOR[1]
        sx = face_w * 1.12 / (cw * self.CROWN_W)
        sy = sx * 0.82
        # pad odozgo pri stavljanju, odlece gore pri skidanju
        by = by - drop * ch * sy * 1.6
        rad = math.radians(angle)
        cos, sin = math.cos(rad), math.sin(rad)
        # matrica: skaliraj -> rotiraj oko tacke na kacketu -> postavi na celo
        m = np.array(
            [[sx * cos, -sy * sin, 0.0], [sx * sin, sy * cos, 0.0]],
            np.float32,
        )
        m[:, 2] = np.array([bx, by]) - m[:, :2] @ np.array([ax, ay], np.float32)
        h, w = frame.shape[:2]
        warped = cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0, 0))
        a = warped[..., 3].astype(np.float32) / 255 * opacity
        if a.max() <= 0:
            return frame
        ys, xs = np.where(a > 0)
        y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
        out = frame.copy()
        roi = out[y0:y1, x0:x1].astype(np.float32)
        aa = a[y0:y1, x0:x1, None]
        out[y0:y1, x0:x1] = (roi * (1 - aa) + warped[y0:y1, x0:x1, :3] * aa).astype(np.uint8)
        return out

    def close(self):
        self.fl.close()


# ----------------------------------------------------------------------------
# Glavna petlja
# ----------------------------------------------------------------------------

def open_virtual_cam(w, h, fps, enabled):
    if not enabled:
        return None
    try:
        import pyvirtualcam

        cam = pyvirtualcam.Camera(width=w, height=h, fps=fps, fmt=pyvirtualcam.PixelFormat.BGR)
        print("[ok] Virtuelna kamera:", cam.device, "-> izaberi je u Google Meetu")
        return cam
    except Exception as e:  # noqa: BLE001
        print("[!] Virtuelna kamera nije dostupna:", e)
        print("    Instaliraj OBS Studio i jednom klikni 'Start Virtual Camera', pa ga ugasi.")
        return None


def main():
    ap = argparse.ArgumentParser(description="Gest efekat za Google Meet")
    ap.add_argument("--camera", type=int, default=0, help="indeks prave kamere (0, 1, ...)")
    ap.add_argument("--width", type=int, default=1280)
    ap.add_argument("--height", type=int, default=720)
    ap.add_argument("--fps", type=int, default=30)
    ap.add_argument("--anime-size", type=int, default=512, help="rezolucija za AI (manje = brze)")
    ap.add_argument("--no-virtual", action="store_true", help="samo pregled, bez virtuelne kamere")
    ap.add_argument("--no-preview", action="store_true", help="bez prozora za pregled")
    ap.add_argument(
        "--ceo-kadar",
        action="store_true",
        help="efekat ide i na pozadinu (podrazumevano je samo na tebi)",
    )
    ap.add_argument("--logo", help="PNG logo kompanije: V znak te obuce u majicu sa tim logom")
    ap.add_argument("--boja", help="boja majice, npr. #1a73e8 (bez ovoga bira se sama)")
    ap.add_argument("--anime", action="store_true", help="uz --logo: i majica i anime stil")
    ap.add_argument("--kacket", help="PNG kacketa: V znak ti ga stavi na glavu (uz --logo logo ide na kacket)")
    args = ap.parse_args()

    cap = cv2.VideoCapture(args.camera)
    cap.set(cv2.CAP_PROP_FRAME_WIDTH, args.width)
    cap.set(cv2.CAP_PROP_FRAME_HEIGHT, args.height)
    cap.set(cv2.CAP_PROP_FPS, args.fps)
    ok, frame = cap.read()
    if not ok:
        raise SystemExit("Ne mogu da otvorim kameru. Probaj --camera 1")
    h, w = frame.shape[:2]

    kacket = Kacket(args.kacket, args.logo) if args.kacket else None
    majica = Majica(args.logo, args.boja) if args.logo and not kacket else None
    use_anime = (majica is None and kacket is None) or args.anime
    styles = build_styles(args.anime_size)
    stylizer = AsyncStylizer(styles)
    tracker = HandTracker()
    segmenter = PersonSegmenter() if use_anime else None
    clothes = ClothesWorker() if majica else None
    only_me = not args.ceo_kadar
    vcam = open_virtual_cam(w, h, args.fps, not args.no_virtual)

    mask = np.zeros((h, w), np.float32)  # 0 = ti, 1 = efekat
    hold = HoldDetector()
    full_anim = None  # (start_time, center, direction) animacija ceo-kadar
    # sa logom pregled nije ogledalo, da logo citas ispravno
    show_hud, mirror = True, majica is None and kacket is None
    fps_t, fps_n, fps = time.time(), 0, 0.0
    diag = math.hypot(w, h)

    print("Radi. Tasteri: q izlaz | s stil | c obrisi | f ceo kadar | p samo ja/sve | h HUD | m ogledalo")
    progress = 0.0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        # kadar se NE okrece: Meet ga sam prikazuje kao ogledalo tebi, a drugi vide logo ispravno
        now = time.time()
        if use_anime:
            stylizer.submit(frame)
        if clothes is not None and (mask.max() > 0 or progress > 0 or full_anim):
            clothes.submit(frame)

        hands = tracker.detect(frame)
        gestures = []
        for pts in hands:
            g, size = classify(pts)
            gestures.append((g, pts, size))

        # gestovi koji se drze (prva ruka koja nije cetkica)
        main_g = next((g for g in gestures if g[0] in ("V", "pesnica", "palac")), None)
        fired, progress = hold.update(main_g[0] if main_g else None, now)
        if kacket is not None:
            if fired == "V":
                kacket.put_on(now)
            elif fired == "pesnica":
                kacket.take_off(now)
            if kacket.needs_face or progress > 0:
                kacket.track(frame, now)
            fired = None if fired in ("V", "pesnica") else fired
        if fired == "V":
            center = tuple(int(v) for v in main_g[1][9])
            if mask.mean() < 0.95:  # V samo ukljucuje, pesnica gasi
                full_anim = (now, center, 1)
        elif fired == "pesnica" and mask.max() > 0:
            center = tuple(int(v) for v in main_g[1][9])
            full_anim = (now, center, -1)
        elif fired == "palac":
            stylizer.next()
            print("Stil:", stylizer.name)

        # animacija: krug koji se siri (u efekat) ili skuplja (nazad u tebe)
        if full_anim:
            t0, c, d = full_anim
            k = min(1.0, (now - t0) / 0.7)
            ease = 1 - (1 - k) ** 3
            circle = np.zeros_like(mask)
            if d > 0:
                cv2.circle(circle, c, int(ease * diag), 1.0, -1, cv2.LINE_AA)
                mask = np.maximum(mask, circle)
            else:
                cv2.circle(circle, c, int((1 - ease) * diag), 1.0, -1, cv2.LINE_AA)
                mask = np.minimum(mask, circle)
            if k >= 1.0:
                full_anim = None
                mask[:] = 1.0 if d > 0 else 0.0

        # spajanje: ti + efekat preko maske, sa mekom ivicom i sjajem na granici
        styled = stylizer.result() if use_anime else frame
        if majica is not None and styled is not None and mask.max() > 0:
            cres = clothes.result()
            if cres is not None:
                styled = majica.apply(styled, cres)
        out = frame
        if styled is not None and mask.min() >= 1.0 and not (only_me and use_anime):
            out = styled
        elif styled is not None and mask.max() > 0:
            # racunamo na 1/4 rezolucije pa uvecavamo: mnogo brze, a ivica je ionako meka
            small = cv2.resize(mask, (w // 4, h // 4), interpolation=cv2.INTER_AREA)
            soft_s = cv2.GaussianBlur(small, (0, 0), 2.5)
            edge_s = cv2.GaussianBlur(np.abs(soft_s - small), (0, 0), 1.2)
            person = None
            if only_me and use_anime:  # efekat i sjaj samo tamo gde si ti, pozadina ostaje prava
                person = segmenter.mask(frame, (w // 4, h // 4))
            elif majica is not None and clothes.result() is not None:
                person = cv2.resize(clothes.result()["person"], (w // 4, h // 4))
            if person is not None:
                soft_s = soft_s * person
                edge_s = edge_s * person
            soft = cv2.resize(soft_s, (w, h))
            glow = np.clip(cv2.resize(edge_s, (w, h)) * 3.0, 0, 1)
            # mesanje boja: cv2 radi brze od numpy na celom kadru
            soft3 = cv2.merge([soft, soft, soft])
            out = cv2.add(
                cv2.multiply(frame.astype(np.float32), 1.0 - soft3),
                cv2.multiply(styled.astype(np.float32), soft3),
            )
            tint = (255 * 0.6, 160 * 0.6, 255 * 0.6)  # roze/ljubicast sjaj na ivici
            out = cv2.add(out, cv2.merge([glow * tint[0], glow * tint[1], glow * tint[2]]))
            out = np.clip(out, 0, 255).astype(np.uint8)

        if kacket is not None:
            out = kacket.draw(out, now)

        if vcam is not None:
            vcam.send(out)

        fps_n += 1
        if now - fps_t >= 1.0:
            fps, fps_n, fps_t = fps_n / (now - fps_t), 0, now

        if not args.no_preview:
            # pregled je kao ogledalo (kao u Meetu), ono sto ide u Meet nije okrenuto
            view = cv2.flip(out, 1) if mirror else out.copy()

            def vx(x):
                return w - 1 - x if mirror else x

            if show_hud:  # HUD se vidi samo tebi, ne ide u Meet
                for g, pts, _ in gestures:
                    for x, y in pts.astype(int):
                        cv2.circle(view, (vx(x), y), 3, (0, 255, 0), -1)
                    x, y = pts[0].astype(int)
                    cv2.putText(view, g, (vx(x) - 20, y + 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 255), 2)
                    if main_g is not None and g == main_g[0] and progress > 0:
                        x, y = main_g[1][9].astype(int)
                        cv2.ellipse(view, (vx(x), y), (40, 40), -90, 0, int(360 * progress), (0, 255, 255), 4)
                info = "%s | %s | %.0f fps | AI %.0f ms | %s" % (
                    "kacket"
                    if kacket
                    else ("majica + logo" + (" + " + stylizer.name if use_anime else ""))
                    if majica
                    else "stil: " + stylizer.name,
                    "samo ja" if only_me else "ceo kadar",
                    fps,
                    stylizer.ms,
                    "VIRTUELNA KAMERA" if vcam else "samo pregled",
                )
                cv2.rectangle(view, (0, 0), (w, 34), (0, 0, 0), -1)
                cv2.putText(view, info, (10, 24), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
            cv2.imshow("Meet efekat (pregled)", view)
            key = cv2.waitKey(1) & 0xFF
            if key == ord("q"):
                break
            if key == ord("s"):
                stylizer.next()
                print("Stil:", stylizer.name)
            if key == ord("c"):
                mask[:] = 0
            if key == ord("f"):
                full_anim = (now, (w // 2, h // 2), 1 if mask.mean() < 0.95 else -1)
            if key == ord("p"):
                only_me = not only_me
                print("Efekat:", "samo na tebi" if only_me else "ceo kadar")
            if key == ord("h"):
                show_hud = not show_hud
            if key == ord("m"):
                mirror = not mirror
        elif vcam is not None:
            vcam.sleep_until_next_frame()

    stylizer.stop()
    tracker.lm.close()
    if segmenter is not None:
        segmenter.close()
    if clothes is not None:
        clothes.stop()
    if kacket is not None:
        kacket.close()
    cap.release()
    if vcam is not None:
        vcam.close()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
