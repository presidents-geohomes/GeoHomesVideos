#!/usr/bin/env python3
"""EN24 · Smoke in the kitchen. So why is it so quiet?

Efectos locales (sin Higgsfield), a partir del banco de la familia 2:
  p3_humo.mp4      f2-coc-celular con humo fino que entra por la derecha (horno) y sube
  p4_detector.mp4  f2-ins-humo-co con el aro en ámbar ("heads-up")
  p5_emma.mp4      f2-coc-celular más cerca de Emma con el celular (pantalla oculta), humo tenue
  p6_detector.mp4  f2-ins-humo-co original (aro verde = todo bien)
  portada_base.jpg fotograma de p3 con el humo a la vista
Uso: python3 planos/EN24/efectos_en24.py [p3 p4 p5 p6 portada]   (desde la raíz del repo)
"""
import os
import subprocess
import sys

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
T2 = "banco/tomas/f2/"
I2 = "banco/insertos/f2/"
RNG = np.random.default_rng(24)


def leer(ruta):
    cap = cv2.VideoCapture(ruta)
    fs = []
    while True:
        ok, f = cap.read()
        if not ok:
            return fs
        if f.shape[1] != W or f.shape[0] != H:
            f = cv2.resize(f, (W, H), interpolation=cv2.INTER_LANCZOS4)
        fs.append(f)


def escribir(frames, nombre):
    sal = os.path.join(AQUI, nombre)
    tmp = sal + ".tmp.mp4"
    vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    for f in frames:
        vw.write(np.clip(f, 0, 255).astype(np.uint8))
    vw.release()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c:v", "libx264", "-crf", "16",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", sal], check=True)
    os.remove(tmp)


def tramo(fs, desde, seg):
    a = int(desde * FPS)
    n = int(seg * FPS)
    out = fs[a:a + n]
    while len(out) < n:  # ida y vuelta si falta
        out += fs[::-1][: n - len(out)]
    return out


# ---------- humo ----------
def ruido_base(h, w, escalas=(6, 12, 24, 48), seed=0):
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), np.float32)
    amp, tot = 1.0, 0.0
    for s in escalas:
        r = rng.random((max(2, h // s), max(2, w // s))).astype(np.float32)
        acc += amp * cv2.resize(r, (w, h), interpolation=cv2.INTER_CUBIC)
        tot += amp
        amp *= 0.55
    acc /= tot
    acc = (acc - acc.min()) / (acc.max() - acc.min() + 1e-6)
    return acc


RUIDO = None


def mascara_humo(t, fuerza, origen=(1030, 950), techo=420):
    """Columna de humo que sale del borde derecho (zona del horno) y sube ondulando
    hacia el techo, abriéndose bajo los gabinetes. t en segundos."""
    global RUIDO
    if RUIDO is None:
        RUIDO = (ruido_base(H * 2, W, (16, 32, 64, 128), seed=1), ruido_base(H * 2, W, (24, 48, 96), seed=2))
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    ox, oy = origen
    # eje de la columna: se inclina hacia la izquierda al subir, con ondulación
    sub = np.clip((oy - yy) / (oy - techo), 0, 1.4)
    eje = ox - 40 * sub - 35 * np.sin(yy / 140.0 + t * 1.3)
    ancho = 45 + 170 * sub ** 1.3
    col = np.exp(-((xx - eje) / ancho) ** 2)
    col *= (yy < oy + 30)
    col *= np.clip((oy + 30 - yy) / 120.0, 0, 1)
    # bajo el techo se extiende y se diluye
    col *= np.clip(1.15 - 0.35 * sub, 0.25, 1)
    col *= np.clip((yy - (techo - 260)) / 260.0, 0, 1)
    # ruido que sube con el tiempo
    off = int((t * 70) % H)
    n1 = RUIDO[0][H - off:2 * H - off]
    off2 = int((t * 45) % H)
    n2 = RUIDO[1][H - off2:2 * H - off2]
    n = 0.6 * n1 + 0.4 * n2
    m = col * np.clip((n - 0.12) * 1.8, 0, 1)
    m = cv2.GaussianBlur(m, (0, 0), 14)
    return np.clip(m * fuerza * 2.0, 0, 0.72)


def con_humo(f, m):
    color = np.array([112, 112, 116], np.float32)  # gris humo (BGR)
    f = f.astype(np.float32)
    a = m[..., None]
    return f * (1 - a) + color * a


def p3():
    fs = tramo(leer(T2 + "f2-coc-celular.mp4"), 0.8, 4.0)
    out = []
    for i, f in enumerate(fs):
        t = i / FPS
        fuerza = 0.15 + 0.85 * min(1.0, t / 2.6)
        out.append(con_humo(f, mascara_humo(t, fuerza)))
    escribir(out, "p3_humo.mp4")
    cv2.imwrite(os.path.join(AQUI, "portada_base.jpg"), np.clip(out[-10], 0, 255).astype(np.uint8),
                [cv2.IMWRITE_JPEG_QUALITY, 95])


def recorte(f, cx, cy, w):
    h = w * H / W
    x0 = int(np.clip(cx - w / 2, 0, W - w))
    y0 = int(np.clip(cy - h / 2, 0, H - h))
    r = f[y0:y0 + int(h), x0:x0 + int(w)]
    r = cv2.resize(r, (W, H), interpolation=cv2.INTER_LANCZOS4)
    bl = cv2.GaussianBlur(r, (0, 0), 2)
    return cv2.addWeighted(r, 1.35, bl, -0.35, 0)


def p5():
    fs = tramo(leer(T2 + "f2-coc-celular.mp4"), 1.2, 3.5)
    out = []
    n = len(fs)
    for i, f in enumerate(fs):
        t = 4.0 + i / FPS
        g = con_humo(f, mascara_humo(t, 0.9))
        w = 700 - 60 * (i / n)  # acercamiento lento a Emma
        out.append(recorte(g, 800, 900, w))
    escribir(out, "p5_emma.mp4")


def a_ambar(f):
    hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV).astype(np.float32)
    verde = (hsv[..., 0] > 32) & (hsv[..., 0] < 95) & (hsv[..., 1] > 12)
    peso = np.clip((hsv[..., 1] - 12) / 30.0, 0, 1) * verde
    peso = cv2.GaussianBlur(peso.astype(np.float32), (0, 0), 1.5)
    h2 = hsv.copy()
    h2[..., 0] = 17  # ámbar en OpenCV (0-180)
    h2[..., 1] = np.minimum(230, hsv[..., 1] * 2.4)
    amb = cv2.cvtColor(h2.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
    p = peso[..., None]
    return f.astype(np.float32) * (1 - p) + amb * p


def p4():
    fs = leer(I2 + "f2-ins-humo-co.mp4")
    seq = fs + fs[::-1][1:]  # ida y vuelta: el aro se enciende, baja y vuelve
    seq = (seq * 2)[: int(3.5 * FPS)]
    escribir([a_ambar(f) for f in seq], "p4_detector.mp4")


def p6():
    fs = leer(I2 + "f2-ins-humo-co.mp4")
    seq = (fs + fs[::-1][1:])[: int(3.0 * FPS)]
    escribir(seq, "p6_detector.mp4")


if __name__ == "__main__":
    que = sys.argv[1:] or ["p3", "p4", "p5", "p6"]
    for q in que:
        if q == "portada":
            q = "p3"
        globals()[q]()
        print("listo", q)
