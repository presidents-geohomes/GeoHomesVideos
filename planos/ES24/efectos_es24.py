#!/usr/bin/env python3
"""ES24 · efecto local (sin Higgsfield): las tiras LED bajo los gabinetes de la cocina
parpadean en azul mientras Mariana lava los platos (aviso visual del timbre).

Sigue el acercamiento de la cámara con ORB + transformación de semejanza respecto al
fotograma 0 y tiñe de azul la luz bajo los dos gabinetes altos (salpicadero y encimera).
Uso: python3 planos/ES24/efectos_es24.py  (desde la raíz del repo)
"""
import subprocess

import cv2
import numpy as np

W, H, FPS = 1080, 1920, 30
SRC = "banco/tomas/f1/f1-coc-platos.mp4"
OUT = "planos/ES24/"

# Zonas de luz bajo los gabinetes en el fotograma 0 (x0, x1, y_borde_gabinete, y_encimera)
ZONAS = [(262, 382, 855, 962), (712, 915, 853, 962)]
AZUL = np.array([255, 150, 40], np.float32)  # BGR


def leer():
    cap = cv2.VideoCapture(SRC)
    fr = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(f)
    return fr


def mascara0():
    m = np.zeros((H, W), np.float32)
    for x0, x1, yb, ye in ZONAS:
        for y in range(yb, ye):
            k = 1.0 - (y - yb) / (ye - yb) * 0.55   # más fuerte junto al gabinete
            m[y, x0:x1] = k
        m[yb - 4:yb + 6, x0 + 6:x1 - 6] = 1.4         # la propia tira de luz
    m = cv2.GaussianBlur(m, (0, 0), 7)
    return m


def pulso(t):
    # tres parpadeos suaves
    v = 0.0
    for a in (0.5, 1.45, 2.4, 3.35):
        if a <= t <= a + 0.75:
            x = (t - a) / 0.75
            v = max(v, np.sin(np.pi * x))
    return v


def main():
    fr = leer()
    orb = cv2.ORB_create(3000)
    g0 = cv2.cvtColor(fr[0], cv2.COLOR_BGR2GRAY)
    k0, d0 = orb.detectAndCompute(g0, None)
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    m0 = mascara0()
    out = []
    for i, f in enumerate(fr):
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        k, d = orb.detectAndCompute(g, None)
        mt = sorted(bf.match(d0, d), key=lambda x: x.distance)[:600]
        p0 = np.float32([k0[x.queryIdx].pt for x in mt])
        p1 = np.float32([k[x.trainIdx].pt for x in mt])
        A, _ = cv2.estimateAffinePartial2D(p0, p1, method=cv2.RANSAC, ransacReprojThreshold=3)
        m = cv2.warpAffine(m0, A, (W, H))
        a = pulso(i / FPS) * 0.85
        ff = f.astype(np.float32)
        lum = ff.mean(axis=2, keepdims=True)
        azul = lum / 255.0 * AZUL * 1.15 + AZUL * 0.25
        mm = np.clip(m * a, 0, 1)[..., None]
        ff = ff * (1 - mm) + azul * mm
        # resplandor suave alrededor
        glow = cv2.GaussianBlur(np.clip(m * a, 0, 1.4), (0, 0), 25)[..., None]
        ff = ff + glow * AZUL * 0.18
        out.append(np.clip(ff, 0, 255).astype(np.uint8))
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                          "-crf", "17", "-pix_fmt", "yuv420p", OUT + "p4_cocina_azul.mp4"],
                         stdin=subprocess.PIPE)
    for f in out:
        p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close()
    p.wait()
    # portada base: fotograma con el azul al máximo
    cv2.imwrite(OUT + "portada_base.jpg", out[int((1.45 + 0.375) * FPS)], [cv2.IMWRITE_JPEG_QUALITY, 92])


if __name__ == "__main__":
    main()
