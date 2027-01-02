#!/usr/bin/env python3
"""EN27 · Why is Mom locking the cat door at sunset?

Efectos locales (sin Higgsfield):
  p1_biscuit.mp4   banco/tomas/f2/f2-bis-ventana.mp4: acercamiento lento a Biscuit en el
                   respaldo del sofá mirando el patio por la ventana (1.0x -> 1.32x)
  p5_cerrada.mp4   banco/insertos/f2/f2-ins-puerta-mascota.mp4, primer fotograma (puerta
                   cerrada) congelado con acercamiento lento; a los 0.8 s se enciende la
                   franja roja de bloqueo en el borde superior de la aleta
  p6_regazo.mp4    banco/tomas/f2/f2-sal-lectura.mp4: acercamiento suave a Lily y Biscuit
  portada_base.jpg Biscuit en el sofá mirando el patio (para la portada)
Uso: python3 planos/EN27/efectos_en27.py   (desde la raíz del repo)
"""
import os
import subprocess

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
ROJO = (60, 60, 255)  # BGR


def leer(ruta, n=None):
    cap = cv2.VideoCapture(ruta)
    fs = []
    while n is None or len(fs) < n:
        ok, f = cap.read()
        if not ok:
            break
        fs.append(f)
    return fs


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
    f = np.clip(f, 0, 255).astype(np.uint8)
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4)


def suave(t):
    return t * t * (3 - 2 * t)


def franja(f, fuerza):
    """Franja de luz roja en el borde superior de la aleta (como la verde del inserto).
    Se mezcla (no se suma) para que sobre el plástico blanco se vea roja y no blanca."""
    f = f.astype(np.float32)
    if fuerza <= 0:
        return f
    nucleo = np.zeros(f.shape[:2], np.float32)
    cv2.line(nucleo, (364, 1216), (476, 1216), 1.0, 5, cv2.LINE_AA)
    nucleo = cv2.GaussianBlur(nucleo, (0, 0), 0.8)
    halo = cv2.GaussianBlur(nucleo, (0, 0), 6) * 1.4
    a_halo = np.clip(halo * 0.45, 0, 0.45)[..., None] * fuerza
    a_nuc = np.clip(nucleo, 0, 1)[..., None] * fuerza
    rojo = np.array([40, 40, 235], np.float32)
    claro = np.array([120, 120, 255], np.float32)
    f = f * (1 - a_halo) + rojo * a_halo
    f = f * (1 - a_nuc) + rojo * a_nuc
    centro = np.zeros(f.shape[:2], np.float32)
    cv2.line(centro, (370, 1216), (470, 1216), 1.0, 1, cv2.LINE_AA)
    a_c = (cv2.GaussianBlur(centro, (0, 0), 0.6) * 0.7)[..., None] * fuerza
    return f * (1 - a_c) + claro * a_c


def p1():
    fs = leer("banco/tomas/f2/f2-bis-ventana.mp4")
    sel = fs[0:int(4.3 * FPS)]
    n = len(sel)
    out = []
    for i, f in enumerate(sel):
        t = suave(i / (n - 1))
        out.append(zoom(f, 1.0 + 0.32 * t, 540 + (800 - 540) * t, 960 + (840 - 960) * t))
    escribir(out, "p1_biscuit.mp4")
    return sel


def p5():
    f0 = leer("banco/insertos/f2/f2-ins-puerta-mascota.mp4", 1)[0]
    n = int(4.3 * FPS)
    out = []
    for i in range(n):
        t = suave(i / (n - 1))
        seg = i / FPS
        fuerza = 0 if seg < 0.8 else min(1.0, (seg - 0.8) / 0.35)
        g = franja(f0, fuerza)
        out.append(zoom(g, 1.45 + 0.4 * t, 470 + (425 - 470) * t, 1180 + (1290 - 1180) * t))
    escribir(out, "p5_cerrada.mp4")


def p6():
    fs = leer("banco/tomas/f2/f2-sal-lectura.mp4")
    sel = fs[0:int(4.6 * FPS)]
    n = len(sel)
    out = []
    for i, f in enumerate(sel):
        t = suave(i / (n - 1))
        out.append(zoom(f, 1.0 + 0.22 * t, 540 + (860 - 540) * t, 960 + (960 - 960) * t))
    escribir(out, "p6_regazo.mp4")


def portada(sel):
    f = zoom(sel[60], 1.3, 800, 860)
    cv2.imwrite(os.path.join(AQUI, "portada_base.jpg"), np.clip(f, 0, 255).astype(np.uint8),
                [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    sel = p1()
    p5()
    p6()
    portada(sel)
