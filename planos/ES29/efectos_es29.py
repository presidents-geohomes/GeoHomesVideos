#!/usr/bin/env python3
"""ES29 · Se durmieron a media película... ¿quién apagó la tele?

Efectos locales (sin Higgsfield), a partir del banco de la familia 1:
  p2_dormidos.mp4  último fotograma de f1-sal-pelicula, quieto (nadie se mueve), acercamiento lento.
  p3_sensor.mp4    f1-ins-sensor-mov pasado a noche (fondo oscuro y frío, el sensor iluminado
                   por la luz tenue de la sala), reencuadrado.
  p4_tele.mp4      mismo fotograma: la pantalla de la tele se apaga (fundido a negro en 0.6 s).
  p5_luces.mp4     tele apagada; las luces de la sala bajan poco a poco (100 % -> ~45 %).
  p6_calma.mp4     sala en penumbra, acercamiento lento a la pareja dormida.
  portada_base.jpg fotograma de la pareja con la tele encendida (gancho).
Uso: python3 planos/ES29/efectos_es29.py   (desde la raíz del repo)
"""
import os
import subprocess

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
TV = (0, 714, 204, 908)  # x0, y0, x1, y1 de la pantalla en f1-sal-pelicula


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
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


BASE = leer("banco/tomas/f1/f1-sal-pelicula.mp4")
QUIETO = BASE[-1].astype(np.float32)

# máscara suave de la pantalla y del resplandor azul que la tele echa sobre la pareja
MASK_TV = np.zeros((H, W), np.float32)
x0, y0, x1, y1 = TV
MASK_TV[y0:y1, x0:x1] = 1.0
MASK_TV = cv2.GaussianBlur(MASK_TV, (0, 0), 2.0)[..., None]
# resplandor: zona fría a la izquierda (pared y cabezas), cae con la distancia a la tele
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
dist = np.sqrt(((xx - 100) / 700) ** 2 + ((yy - 820) / 650) ** 2)
GLOW = np.clip(1.0 - dist, 0, 1)[..., None]


def tele(f, apagado):
    """apagado 0 = tele encendida, 1 = pantalla negra y sin resplandor azul."""
    out = f.copy()
    negro = np.full_like(f, 0)
    negro[..., 0] = 14
    negro[..., 1] = 13
    negro[..., 2] = 12
    # reflejo leve en la pantalla apagada
    refl = np.clip((yy - y0) / max(1, y1 - y0), 0, 1)[..., None] * 8
    pantalla = negro + refl
    out = out * (1 - MASK_TV * apagado) + pantalla * (MASK_TV * apagado)
    # quitar el azul del resplandor: bajar canal azul y un poco el brillo cerca de la tele
    k = GLOW * apagado * (1 - MASK_TV)
    out[..., 0:1] = out[..., 0:1] * (1 - 0.35 * k)
    out[..., 1:2] = out[..., 1:2] * (1 - 0.18 * k)
    out[..., 2:3] = out[..., 2:3] * (1 - 0.10 * k)
    return out


def luces(f, nivel):
    """nivel 1 = luces de siempre; ~0.45 = luz nocturna. Baja más las zonas brillantes."""
    lum = f.mean(axis=2, keepdims=True) / 255.0
    factor = nivel + (1 - nivel) * 0.25 * (1 - lum)  # las sombras bajan algo menos
    out = f * factor
    # un toque cálido de luz nocturna
    out[..., 2] *= 1.04
    out[..., 0] *= 0.96
    return out


def p2():
    n = int(4.4 * FPS)
    escribir([zoom(QUIETO, 1.0 + 0.10 * suave(i / (n - 1)), 520, 1150) for i in range(n)],
             "p2_dormidos.mp4")


def p3():
    fs = leer("banco/insertos/f1/f1-ins-sensor-mov.mp4")
    n_out = int(3.9 * FPS)
    out = []
    for i in range(n_out):
        pos = i * (len(fs) - 1) / (n_out - 1)
        a = int(pos)
        b = min(a + 1, len(fs) - 1)
        w = pos - a
        f = cv2.addWeighted(fs[a], 1 - w, fs[b], w, 0).astype(np.float32)
        hsv = cv2.cvtColor(f.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32)
        # sensor = blanco poco saturado y claro; el resto se oscurece como de noche
        blanco = ((hsv[..., 1] < 45) & (hsv[..., 2] > 95)).astype(np.float32)
        k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (81, 81))
        blanco = cv2.morphologyEx(blanco, cv2.MORPH_CLOSE, k)  # incluye la lente del sensor
        blanco = cv2.morphologyEx(blanco, cv2.MORPH_OPEN, cv2.getStructuringElement(
            cv2.MORPH_ELLIPSE, (31, 31)))  # quita brillos sueltos del fondo
        blanco = cv2.GaussianBlur(blanco, (0, 0), 6)[..., None]
        fondo = cv2.GaussianBlur(f, (0, 0), 7)
        fondo = 255 * (fondo / 255.0) ** 1.6  # comprime las zonas claras (ventana)
        noche = fondo * 0.2
        noche[..., 0] = noche[..., 0] * 1.35 + 6  # frío
        noche[..., 2] = noche[..., 2] * 0.85
        sensor = f * 0.62
        sensor[..., 0] *= 0.93
        g = noche * (1 - blanco) + sensor * blanco
        # mantener viva la lucecita roja del sensor
        rojo = ((hsv[..., 0] < 10) | (hsv[..., 0] > 170)) & (hsv[..., 1] > 120) & (hsv[..., 2] > 120)
        rojo = cv2.GaussianBlur(rojo.astype(np.float32), (0, 0), 2)[..., None]
        g = g * (1 - rojo) + f * rojo
        out.append(zoom(g, 1.25 + 0.04 * (i / (n_out - 1)), 760, 820))
    escribir(out, "p3_sensor.mp4")


def p4():
    n = int(4.4 * FPS)
    out = []
    for i in range(n):
        t = i / FPS
        ap = suave((t - 1.0) / 0.6)
        out.append(zoom(tele(QUIETO, ap), 1.10, 420, 1000))
    escribir(out, "p4_tele.mp4")


def p5():
    n = int(3.9 * FPS)
    apagada = tele(QUIETO, 1.0)
    out = []
    for i in range(n):
        t = i / FPS
        nivel = 1.0 - 0.55 * suave((t - 0.4) / 2.6)
        out.append(zoom(luces(apagada, nivel), 1.10, 420, 1000))
    escribir(out, "p5_luces.mp4")


def p6():
    n = int(4.4 * FPS)
    oscura = luces(tele(QUIETO, 1.0), 0.45)
    escribir([zoom(oscura, 1.10 + 0.15 * suave(i / (n - 1)), 520, 1150) for i in range(n)],
             "p6_calma.mp4")


if __name__ == "__main__":
    p2()
    p3()
    p4()
    p5()
    p6()
    cv2.imwrite(os.path.join(AQUI, "portada_base.jpg"), BASE[-1], [cv2.IMWRITE_JPEG_QUALITY, 95])
