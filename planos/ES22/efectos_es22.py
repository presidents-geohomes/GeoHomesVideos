#!/usr/bin/env python3
"""ES22 · efectos locales (sin Higgsfield) sobre tomas del banco y fotos aprobadas.

p3_puerta_bloqueada.mp4 : puerta inteligente de Floyd cerrada, luces en ROJO parpadeando (bloqueada).
p5_lanai_vacio.mp4      : lanai al atardecer, vacío (la cámara ya no ve el sapo).
p7_floyd_lanai.mp4      : Floyd tumbado en el lanai al atardecer, a salvo.
Uso: python3 planos/ES22/efectos_es22.py  (desde la raíz del repo)
"""
import subprocess

import cv2
import numpy as np

W, H, FPS = 1080, 1920, 30
PUERTA = "banco/insertos/f1/f1-ins-puerta-mascota.mp4"
LANAI_VACIO = "planos/ES14/p1_final.png"
LANAI_FLOYD = "planos/ES14/p5_floyd_b_1.png"
OUT = "planos/ES22/"


def escribir(frames, nombre):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                          "-crf", "17", "-pix_fmt", "yuv420p", OUT + nombre], stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close()
    p.wait()


def zoom(img, k, cx=0.5, cy=0.5):
    h, w = img.shape[:2]
    nw, nh = w / k, h / k
    x0 = min(max(cx * w - nw / 2, 0), w - nw)
    y0 = min(max(cy * h - nh / 2, 0), h - nh)
    M = np.float32([[k, 0, -x0 * k], [0, k, -y0 * k]])
    return cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)


def atardecer(img):
    """Luz de atardecer (misma hora que floyd-lanai y la cámara del lanai)."""
    f = img.astype(np.float32) / 255
    b, g, r = cv2.split(f)
    r = np.clip(r * 1.0 + 0.02, 0, 1)
    g = g * 0.89
    b = b * 0.70
    f = np.power(cv2.merge([b, g, r]), 1.1) * 0.95
    Y, X = np.ogrid[:H, :W]
    v = 1 - 0.30 * (((X - W / 2) / (W / 2)) ** 2 + ((Y - H / 2) / (H / 2)) ** 2)
    f = f * v[..., None]
    return (np.clip(f, 0, 1) * 255).astype(np.uint8)


def primer_fotograma(ruta, t):
    cap = cv2.VideoCapture(ruta)
    cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000)
    ok, f = cap.read()
    return cv2.resize(f, (W, H))


def p3():
    base = primer_fotograma(PUERTA, 0.1)  # luces apagadas, tapa cerrada
    n = int(3.5 * FPS)
    leds = [(680, 680), (718, 680)]
    frames = []
    for i in range(n):
        t = i / FPS
        k = 1.0 + 0.06 * (i / n)
        on = 0.55 + 0.45 * (0.5 + 0.5 * np.cos(2 * np.pi * t / 0.9))  # parpadeo
        img = base.copy()
        capa = np.zeros_like(img, dtype=np.float32)
        for (x, y) in leds:
            cv2.circle(capa, (x, y), 9, (40, 40, 255), 3, cv2.LINE_AA)
        halo = cv2.GaussianBlur(capa, (0, 0), 6)
        img = np.clip(img.astype(np.float32) + (halo * 1.4 + capa * 0.9) * on, 0, 255).astype(np.uint8)
        frames.append(zoom(img, k, 0.5, 0.42))
    escribir(frames, "p3_puerta_bloqueada.mp4")


def lento(ruta, nombre, seg, k0, k1, cx0, cx1, cy, subir=0.0):
    img = atardecer(cv2.resize(cv2.imread(ruta), (W, H), interpolation=cv2.INTER_AREA))
    if subir:  # sube la foto (el piso en sombra se extiende abajo) para que el subtítulo no tape a nadie
        M = np.float32([[1, 0, 0], [0, 1, -subir * H]])
        img = cv2.warpAffine(img, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    n = int(seg * FPS)
    frames = []
    for i in range(n):
        a = i / (n - 1)
        a = a * a * (3 - 2 * a)
        frames.append(zoom(img, k0 + (k1 - k0) * a, cx0 + (cx1 - cx0) * a, cy))
    escribir(frames, nombre)


if __name__ == "__main__":
    p3()
    lento(LANAI_VACIO, "p5_lanai_vacio.mp4", 3.5, 1.04, 1.10, 0.45, 0.50, 0.62)
    lento(LANAI_FLOYD, "p7_floyd_lanai.mp4", 4.5, 1.02, 1.08, 0.42, 0.40, 0.60, subir=0.13)
    print("listo")
