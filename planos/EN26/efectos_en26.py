#!/usr/bin/env python3
"""EN26 · Dad's tools haven't moved in months. Why no rust?

Efectos locales (sin Higgsfield), a partir de banco/tomas/f2/f2-gar-interior.mp4
(garaje con la SUV, el banco de trabajo del papá, el calentador y el deshumidificador
blanco que ya está en la toma, en el piso junto al calentador):
  p1_banco.mp4     acercamiento lento al banco de trabajo del papá (1.0x -> 1.28x)
  p3_sensor.mp4    plano cerrado del calentador, el deshumidificador y el banco; la luz
                   del deshumidificador parpadea en ámbar (mide la humedad)
  p5_enciende.mp4  mismo plano: la luz pasa de apagada a blanca (se enciende)
  p6_seco.mp4      se aleja del rincón al garaje entero, la luz blanca encendida
  portada_base.jpg fotograma del banco de trabajo (para la portada)
Uso: python3 planos/EN26/efectos_en26.py   (desde la raíz del repo)
"""
import os
import subprocess

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
SRC = "banco/tomas/f2/f2-gar-interior.mp4"
LED = (698, 992)   # frente del deshumidificador (x 670-727, y 977-1055 en la toma)


def leer(ruta):
    cap = cv2.VideoCapture(ruta)
    fs = []
    while True:
        ok, f = cap.read()
        if not ok:
            return fs
        fs.append(limpiar(f))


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


def limpiar(f):
    """Borra las letras y calcomanías del cuadro de la bici de Lily (sin marcas)."""
    x0, y0, x1, y1 = 880, 1050, 940, 1135
    c = f[y0:y1, x0:x1]
    hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
    h, s_, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    blanco = (v > 120) & (s_ < 110)
    rosa = ((h < 12) | (h > 140)) & (s_ > 60) & (v > 70)
    m = ((blanco | rosa) * 255).astype(np.uint8)
    m = cv2.dilate(m, np.ones((3, 3), np.uint8), iterations=2)
    f = f.copy()
    f[y0:y1, x0:x1] = cv2.inpaint(c, m, 4, cv2.INPAINT_TELEA)
    return f


def luz(f, color, fuerza):
    """Luz de estado pequeña con halo suave (color BGR, fuerza 0-1)."""
    f = f.astype(np.float32)
    if fuerza <= 0:
        return f
    capa = np.zeros_like(f)
    cv2.ellipse(capa, LED, (12, 6), 0, 0, 360, color, -1, cv2.LINE_AA)
    halo = cv2.GaussianBlur(capa, (0, 0), 8) * 1.8
    nucleo = np.zeros_like(f)
    cv2.rectangle(nucleo, (LED[0] - 7, LED[1] - 1), (LED[0] + 7, LED[1] + 1), color, -1, cv2.LINE_AA)
    cv2.rectangle(nucleo, (LED[0] - 5, LED[1]), (LED[0] + 5, LED[1]), (255, 255, 255), -1)
    nucleo = cv2.GaussianBlur(nucleo, (0, 0), 0.8)
    return f + fuerza * (halo * 0.6 + nucleo * 1.0)


def zoom(f, z, cx, cy):
    cw, ch = W / z, H / z
    x0 = min(max(cx - cw / 2, 0), W - cw)
    y0 = min(max(cy - ch / 2, 0), H - ch)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    f = np.clip(f, 0, 255).astype(np.uint8)
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4)


def suave(t):
    return t * t * (3 - 2 * t)


AMBAR = (40, 170, 255)
BLANCA = (255, 235, 200)
RINCON = (735, 985)


def p1(fs):
    out = []
    sel = fs[0:int(3.8 * FPS)]
    n = len(sel)
    for i, f in enumerate(sel):
        t = suave(i / (n - 1))
        z = 1.0 + 0.28 * t
        cx = 540 + (840 - 540) * t
        cy = 960 + (930 - 960) * t
        out.append(zoom(f, z, cx, cy))
    escribir(out, "p1_banco.mp4")


def p3(fs):
    out = []
    sel = fs[10:10 + int(3.8 * FPS)]
    n = len(sel)
    for i, f in enumerate(sel):
        t = suave(i / (n - 1))
        seg = i / FPS
        parpadeo = 1.0 if (seg % 0.9) < 0.45 else 0.25
        g = luz(f, AMBAR, parpadeo if seg > 0.4 else 0)
        out.append(zoom(g, 2.4 + 0.15 * t, *RINCON))
    escribir(out, "p3_sensor.mp4")


def p5(fs):
    out = []
    sel = fs[30:30 + int(3.8 * FPS)]
    n = len(sel)
    for i, f in enumerate(sel):
        seg = i / FPS
        fuerza = 0 if seg < 0.7 else min(1.0, (seg - 0.7) / 0.35)
        g = luz(f, BLANCA, fuerza)
        out.append(zoom(g, 2.55, *RINCON))
    escribir(out, "p5_enciende.mp4")


def p6(fs):
    out = []
    sel = fs[20:20 + int(4.3 * FPS)]
    n = len(sel)
    for i, f in enumerate(sel):
        t = suave(i / (n - 1))
        z = 2.55 + (1.0 - 2.55) * t
        cx = RINCON[0] + (540 - RINCON[0]) * t
        cy = RINCON[1] + (960 - RINCON[1]) * t
        out.append(zoom(luz(f, BLANCA, 1.0), z, cx, cy))
    escribir(out, "p6_seco.mp4")


def portada(fs):
    f = zoom(fs[40], 1.22, 820, 930)
    cv2.imwrite(os.path.join(AQUI, "portada_base.jpg"), np.clip(f, 0, 255).astype(np.uint8),
                [cv2.IMWRITE_JPEG_QUALITY, 94])


if __name__ == "__main__":
    fs = leer(SRC)
    p1(fs)
    p3(fs)
    p5(fs)
    p6(fs)
    portada(fs)
