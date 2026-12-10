#!/usr/bin/env python3
"""ES23 · efectos locales (sin Higgsfield) sobre el inserto del enchufe inteligente.

p3_enchufe_encendido.mp4 : enchufe con la luz encendida (la plancha sigue conectada).
p5_enchufe_apagado.mp4   : mismo inserto al revés: la luz del enchufe se APAGA.
En ambos se borra el texto pequeño grabado en el enchufe (inpaint).
Uso: python3 planos/ES23/efectos_es23.py  (desde la raíz del repo)
"""
import subprocess

import cv2
import numpy as np

W, H, FPS = 1080, 1920, 30
SRC = "banco/insertos/f1/f1-ins-enchufes.mp4"
OUT = "planos/ES23/"


def leer():
    cap = cv2.VideoCapture(SRC)
    fr = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(f)
    return fr


def limpiar(f):
    m = np.zeros(f.shape[:2], np.uint8)
    m[862:928, 596:722] = 255
    m[f[..., 1] < 70] = 0
    g = cv2.inpaint(f, m, 9, cv2.INPAINT_TELEA)
    blur = cv2.GaussianBlur(g, (0, 0), 6)
    mm = cv2.GaussianBlur(m, (0, 0), 6).astype(np.float32)[..., None] / 255
    return (g * (1 - mm) + blur * mm).astype(np.uint8)


def escribir(frames, nombre):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                          "-crf", "17", "-pix_fmt", "yuv420p", OUT + nombre], stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(np.ascontiguousarray(f).tobytes())
    p.stdin.close()
    p.wait()


fr = [limpiar(f) for f in leer()]
escribir(fr, "p3_enchufe_encendido.mp4")
escribir(fr[::-1], "p5_enchufe_apagado.mp4")
