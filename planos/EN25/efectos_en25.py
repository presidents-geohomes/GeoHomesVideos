#!/usr/bin/env python3
"""EN25 · Biscuit swears nobody fed him. Is he lying?

Efectos locales (sin Higgsfield), a partir del banco de la familia 2:
  p4_biscuit.mp4   f2-bis-come con acercamiento lento a Biscuit junto a su comedero vacío
                   (de 1.6x a 2.0x), para el momento en que el altavoz responde.
  portada_base.jpg fotograma de f2-bis-come (Biscuit sentado junto al comedero vacío)
Uso: python3 planos/EN25/efectos_en25.py   (desde la raíz del repo)
"""
import os
import subprocess

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
SRC = "banco/tomas/f2/f2-bis-come.mp4"


def leer(ruta):
    cap = cv2.VideoCapture(ruta)
    fs = []
    while True:
        ok, f = cap.read()
        if not ok:
            return fs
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


def p4():
    fs = leer(SRC)[15:15 + 4 * FPS]
    # centro del encuadre: entre Biscuit (x 30-235, y 1000-1330) y su comedero (x 220-340)
    cx, cy = 230, 1100
    out = []
    n = len(fs)
    for i, f in enumerate(fs):
        t = i / max(1, n - 1)
        t = t * t * (3 - 2 * t)
        z = 1.6 + 0.4 * t
        cw, ch = W / z, H / z
        x0 = min(max(cx - cw / 2, 0), W - cw)
        y0 = min(max(cy - ch * 0.55, 0), H - ch)
        M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
        out.append(cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4))
    escribir(out, "p4_biscuit.mp4")


def portada():
    f = leer(SRC)[30]
    cv2.imwrite(os.path.join(AQUI, "portada_base.jpg"), f, [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    p4()
    portada()
