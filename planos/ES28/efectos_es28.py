#!/usr/bin/env python3
"""ES28 · Daniel corta jardines toda la semana... ¿y quién corta el suyo?

Efectos locales (sin Higgsfield), a partir del banco de la familia 1:
  p2_siesta.mp4    f1-sal-siesta reencuadrado (1.15x -> 1.2x) para que Floyd quede por encima
                   de los subtítulos.
  p3_jardin.mp4    f1-ext-dia (desde 1.5 s) con acercamiento al jardín de enfrente vacío.
  p4_podadora.mp4  f1-ins-podadora a cámara un poco más lenta (3.0 s -> 3.6 s), reencuadrada
                   (1.5x) para que la podadora quede por encima de los subtítulos.
  p6_siesta.mp4    f1-sal-siesta con acercamiento lento a Daniel y Floyd dormidos (1.0x -> 1.25x).
  portada_base.jpg fotograma de f1-sal-siesta (Daniel y Floyd de siesta).
Uso: python3 planos/ES28/efectos_es28.py   (desde la raíz del repo)
"""
import os
import subprocess

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30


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


def zoom(f, z, cx, cy):
    cw, ch = W / z, H / z
    x0 = min(max(cx - cw / 2, 0), W - cw)
    y0 = min(max(cy - ch / 2, 0), H - ch)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4)


def suave(t):
    return t * t * (3 - 2 * t)


def p2():
    fs = leer("banco/tomas/f1/f1-sal-siesta.mp4")[:int(4.5 * FPS)]
    n = len(fs)
    escribir([zoom(f, 1.15 + 0.05 * suave(i / max(1, n - 1)), 520, 1180) for i, f in enumerate(fs)],
             "p2_siesta.mp4")


def p3():
    fs = leer("banco/tomas/f1/f1-ext-dia.mp4")[int(1.5 * FPS):]
    n = len(fs)
    escribir([zoom(f, 1.0 + 0.3 * suave(i / max(1, n - 1)), 540, 1250) for i, f in enumerate(fs)],
             "p3_jardin.mp4")


def p4():
    fs = leer("banco/insertos/f1/f1-ins-podadora.mp4")
    n_out = int(3.6 * FPS)
    out = []
    for i in range(n_out):
        # remuestreo temporal con mezcla de fotogramas vecinos (cámara lenta suave)
        pos = i * (len(fs) - 1) / (n_out - 1)
        a = int(pos)
        b = min(a + 1, len(fs) - 1)
        w = pos - a
        f = cv2.addWeighted(fs[a], 1 - w, fs[b], w, 0)
        z = 1.5 + 0.04 * suave(i / (n_out - 1))
        out.append(zoom(f, z, 640, 1300))
    escribir(out, "p4_podadora.mp4")


def p6():
    fs = leer("banco/tomas/f1/f1-sal-siesta.mp4")[:int(4.5 * FPS)]
    n = len(fs)
    out = []
    # centro entre Daniel en el sofá y Floyd en la alfombra
    for i, f in enumerate(fs):
        z = 1.0 + 0.25 * suave(i / max(1, n - 1))
        out.append(zoom(f, z, 500, 1180))
    escribir(out, "p6_siesta.mp4")
    cv2.imwrite(os.path.join(AQUI, "portada_base.jpg"), fs[45], [cv2.IMWRITE_JPEG_QUALITY, 95])


if __name__ == "__main__":
    p2()
    p3()
    p4()
    p6()
