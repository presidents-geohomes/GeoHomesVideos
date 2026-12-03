#!/usr/bin/env python3
"""ES21 · efectos locales (sin Higgsfield) sobre tomas del banco.

p2_pickup_encendida.mp4  : garaje cerrado, faros de la pickup encendidos (motor en marcha).
p4_detector_rojo.mp4     : detector de humo/CO con el aro en rojo, parpadeando.
p5_garaje_se_abre.mp4    : garaje cerrado -> la puerta sube sola (cortina hacia arriba) -> abierto.
p7_garaje_abierto.mp4    : garaje abierto, faros encendidos, aire limpio.
Uso: python3 planos/ES21/efectos_es21.py  (desde la raíz del repo)
"""
import subprocess

import cv2
import numpy as np

W, H, FPS = 1080, 1920, 30
CERRADO = "banco/tomas/f1/f1-auto-sedan-cargando.mp4"
ABIERTO = "banco/tomas/f1/f1-gar-interior.mp4"
DETECTOR = "banco/insertos/f1/f1-ins-humo-co.mp4"
OUT = "planos/ES21/"


def leer(ruta):
    cap = cv2.VideoCapture(ruta)
    fr = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(cv2.resize(f, (W, H)))
    return fr


def escribir(frames, nombre):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                          "-crf", "17", "-pix_fmt", "yuv420p", OUT + nombre], stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close()
    p.wait()


def glow(img, cx, cy, r, color, fuerza):
    capa = np.zeros_like(img, dtype=np.float32)
    cv2.circle(capa, (cx, cy), r, color, -1)
    capa = cv2.GaussianBlur(capa, (0, 0), r * 0.9)
    return np.clip(img.astype(np.float32) + capa * fuerza, 0, 255).astype(np.uint8)


_CAPA = None


def faros(img, k=1.0):
    global _CAPA
    if _CAPA is None:
        z = np.zeros((H, W, 3), np.uint8)
        c = glow(z, 330, 1027, 48, (255, 250, 240), 1.1)   # faro
        c = glow(c, 330, 1027, 120, (255, 245, 225), 0.35)  # halo
        c = glow(c, 333, 1113, 18, (255, 250, 240), 1.0)    # antiniebla
        c = glow(c, 335, 1330, 70, (255, 245, 225), 0.18)   # reflejo en el piso
        _CAPA = c.astype(np.float32)
    return np.clip(img.astype(np.float32) + _CAPA * k, 0, 255).astype(np.uint8)


import sys
PARTES = sys.argv[1:] or ["p2", "p4", "p5", "p7"]
cerr = leer(CERRADO) if {"p2", "p5"} & set(PARTES) else None
abie = leer(ABIERTO) if {"p5", "p7"} & set(PARTES) else None

# ---- p2: pickup encendida en garaje cerrado ----
if "p2" in PARTES:
    p2 = []
    for i, f in enumerate(cerr[:int(4.2 * FPS)]):
        k = min(1.0, i / 6.0)  # se encienden al principio
        dy = 1 if (i % 4) < 2 else 0  # leve vibración del motor
        M = np.float32([[1, 0, 0], [0, 1, dy]])
        f2 = cv2.warpAffine(f, M, (W, H), borderMode=cv2.BORDER_REPLICATE)
        p2.append(faros(f2, k))
    escribir(p2, "p2_pickup_encendida.mp4")
    del p2

# ---- p4: detector en rojo ----
# La luz verde del inserto se pasa a rojo cambiando los canales verde y rojo solo donde
# domina el verde (la pared beige y el detector blanco no cambian).
# Recorte 1.5x para quitar la cocina del fondo.
def recorte(f):
    return cv2.resize(f[310:1590, 260:980], (W, H), interpolation=cv2.INTER_CUBIC)


if "p4" in PARTES:
    det = leer(DETECTOR)
    p4 = []
    for f in det:
        f = f.astype(np.float32)
        b_, g_, r_ = f[..., 0], f[..., 1], f[..., 2]
        # verde que la luz añade sobre lo "apagado" (pared beige y plástico blanco dan ~0)
        croma = np.clip((np.maximum(np.maximum(r_, g_), b_) - np.minimum(np.minimum(r_, g_), b_) - 25) / 25.0, 0, 1)
        e = np.clip(g_ - (0.80 * r_ + 0.13 * b_) - 3, 0, 255) * croma
        e = cv2.GaussianBlur(e, (0, 0), 1.0)
        out = f.copy()
        out[..., 1] = g_ - e * 1.05
        out[..., 2] = r_ + e * 1.3
        out[..., 0] = b_ - e * 0.15
        p4.append(recorte(np.clip(out, 0, 255).astype(np.uint8)))
    while len(p4) < int(3.2 * FPS):
        p4.append(p4[-1])
    escribir(p4, "p4_detector_rojo.mp4")
    del det, p4

# ---- p5: la puerta del garaje sube sola ----
if "p5" in PARTES or "p7" in PARTES:
    x0, x1, ytop, ybot = 300, 805, 798, 1070
    ref = cerr[0]
    hsv = cv2.cvtColor(ref, cv2.COLOR_BGR2HSV)
    puerta = ((hsv[..., 2] > 120) & (hsv[..., 1] < 70)).astype(np.float32)
    zona = np.zeros((H, W), np.float32)
    zona[ytop:ybot, x0:x1] = 1
    mask_puerta = cv2.GaussianBlur(puerta * zona, (0, 0), 2)

    pre, sube, post = int(1.0 * FPS), int(2.0 * FPS), int(1.6 * FPS)
    p5 = []
    for i in range(pre):
        p5.append(faros(cerr[min(i + int(1.5 * FPS), len(cerr) - 1)]))
    for j in range(sube):
        t = (j + 1) / sube
        t = t * t * (3 - 2 * t)  # suave
        c = cerr[min(pre + j + int(1.5 * FPS), len(cerr) - 1)].astype(np.float32)
        a = abie[min(j, len(abie) - 1)].astype(np.float32)
        # luz general pasa poco a poco a la del garaje abierto
        base = c * (1 - t) + a * t
        # dentro del hueco de la puerta: la puerta sube (se desplaza hacia arriba) y deja ver afuera
        L = int(ybot - (ybot - ytop) * t)
        # por encima de L sigue la puerta; por debajo ya se ve afuera; borde inferior oscuro de la puerta
        capa = a.copy()
        capa[ytop:L] = c[ytop:L]
        if ytop < L < ybot:
            capa[max(ytop, L - 7):L] = capa[max(ytop, L - 7):L] * 0.45
        m = mask_puerta[..., None]
        fr = base * (1 - m) + capa * m
        p5.append(faros(np.clip(fr, 0, 255).astype(np.uint8)))
    for j in range(post):
        p5.append(faros(abie[min(sube + j, len(abie) - 1)]))
    escribir(p5, "p5_garaje_se_abre.mp4")

    # ---- p7: garaje abierto, aire limpio ----
    p7 = [faros(f) for f in abie[:int(4.2 * FPS)]]
    escribir(p7, "p7_garaje_abierto.mp4")

print("ok")
