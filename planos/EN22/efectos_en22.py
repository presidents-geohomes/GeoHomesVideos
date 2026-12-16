#!/usr/bin/env python3
"""EN22 · It's almost Christmas. Why is this house dark?

Efectos locales (sin Higgsfield), a partir del banco y el catálogo:
  p1_casa_oscura.mp4     f2-esp-navidad con luces de Navidad, porche y ventana apagados
  p2_biscuit_noche.mp4   f2-sal-noche + Biscuit (recortado de f2-bis-ventana) mirando por la ventana
  p3_enchufe.mp4         enchufe exterior del catálogo, de noche; sus LED verdes se encienden
  p4_casa_enciende.mp4   la misma casa de p1: se encienden porche, columnas y palmera, en orden
Uso: python3 planos/EN22/efectos_en22.py   (desde la raíz del repo)
"""
import os
import subprocess
import sys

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
        fs.append(cv2.resize(f, (W, H)) if f.shape[:2] != (H, W) else f)


def escribir(frames, nombre):
    sal = os.path.join(AQUI, nombre)
    tmp = sal + ".tmp.mp4"
    vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    for f in frames:
        vw.write(np.clip(f, 0, 255).astype(np.uint8))
    vw.release()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c:v", "libx264", "-crf", "17",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", sal], check=True)
    os.remove(tmp)


def suave(t, a, b):
    k = float(np.clip((t - a) / (b - a), 0, 1))
    return k * k * (3 - 2 * k)


# ---------- casa ----------
def casa_apagada(f):
    """Misma toma con toda la luz cálida apagada: queda solo la luz azul del cielo."""
    x = f.astype(np.float32)
    b, g, r = x[..., 0], x[..., 1], x[..., 2]
    calido = np.clip((r - b + 22) / 22.0, 0, 1)       # todo lo que no es cielo azul
    foco = np.zeros((H, W), np.float32)                 # farol del porche (casi blanco)
    foco[940:1130, 420:640] = (f[940:1130, 420:640].min(-1) > 60)
    calido = np.maximum(calido, np.clip(cv2.GaussianBlur(cv2.dilate(foco, np.ones((9, 9))), (0, 0), 3) * 1.5, 0, 1))
    calido = cv2.GaussianBlur(calido, (0, 0), 2)
    lum = 0.25 * b + 0.5 * g + 0.25 * r
    # quita los puntos de luz (bombillitos) con apertura, conserva texturas grandes
    plana = cv2.morphologyEx(lum, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (13, 13)))
    plana = cv2.GaussianBlur(plana, (0, 0), 1.5)
    chispa = np.clip((lum - plana) / 25.0, 0, 1) * (lum > 70)
    chispa = cv2.GaussianBlur(cv2.dilate(chispa.astype(np.float32), np.ones((5, 5))), (0, 0), 2)
    chispa = np.clip(chispa * 1.5, 0, 1)
    l2 = lum * (1 - chispa) + plana * chispa
    l2 = 84 * (1 - np.exp(-l2 / 95.0))                  # comprime: nada brilla
    noche = np.stack([l2 * 1.30 + 4, l2 * 0.82 + 2, l2 * 0.62 + 1], -1)
    y = x * (1 - calido[..., None]) + noche * calido[..., None]
    # adentro solo queda una lámpara bajita: la ventana apenas se ve tibia
    v = np.zeros((H, W), np.float32)
    v[1008:1145, 735:840] = 1
    v = cv2.GaussianBlur(v, (0, 0), 4)[..., None]
    return y * (1 - v) + (y * 0.5 + x * 0.27) * v


def mascaras_casa():
    """Pesos espaciales 0..1 (suman 1) para encender por zonas: porche, columnas, palmera."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    palmera = 1 / (1 + np.exp(-((xx - 770) / 12))) / (1 + np.exp(np.clip((yy - 925) / 10, -50, 50)))
    tronco = 1 / (1 + np.exp(-((xx - 1052) / 5)))
    palmera = np.maximum(palmera, tronco)
    resto = 1 - palmera
    return resto, palmera


def casa():
    fs = leer("banco/tomas/f2/f2-esp-navidad.mp4")
    osc = [np.clip(casa_apagada(f), 0, 255).astype(np.uint8) for f in fs]
    escribir(osc[:int(4.6 * FPS)], "p1_casa_oscura.mp4")
    resto, palmera = mascaras_casa()
    out = []
    for i, (f, o) in enumerate(zip(fs, osc)):
        t = i / FPS
        k1 = suave(t, 0.9, 1.25)
        k2 = suave(t, 1.6, 2.1)
        m = (resto * k1 + palmera * k2)[..., None]
        out.append(np.clip(o * (1 - m) + f * m, 0, 255).astype(np.uint8))
    escribir(out, "p4_casa_enciende.mp4")


# ---------- Biscuit de noche ----------
def biscuit():
    dia = leer("banco/tomas/f2/f2-bis-ventana.mp4")
    noche = leer("banco/tomas/f2/f2-sal-noche.mp4")
    fondo = noche[0].astype(np.float32)
    # gato en el cuadro de día (aprox.) -> caja de trabajo
    X0, Y0, X1, Y1 = 730, 700, 960, 960
    # la toma de día y la de noche casi coinciden: desplazamiento medido con el sofá
    DX, DY = -2, -10
    out = []
    n = int(4.2 * FPS)
    for i in range(n):
        roi = dia[min(i, len(dia) - 1)][Y0:Y1, X0:X1]
        hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
        nar = ((hsv[..., 0] >= 6) & (hsv[..., 0] <= 20) & (hsv[..., 1] > 140) & (hsv[..., 2] > 75)).astype(np.uint8)
        nar = cv2.morphologyEx(nar, cv2.MORPH_OPEN, np.ones((3, 3)))
        nn, lab, st, _ = cv2.connectedComponentsWithStats(nar)
        m = np.zeros_like(nar)
        if nn > 1:
            j = 1 + int(np.argmax(st[1:, 4]))
            m = (lab == j).astype(np.uint8)
        m = cv2.morphologyEx(m, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11)))
        a = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.3)
        # de noche: lámpara a la izquierda del gato lo ilumina desde ese lado
        g = roi.astype(np.float32)
        xs = np.linspace(0, 1, g.shape[1])[None, :, None]
        luz = 0.62 - 0.34 * np.clip((xs - 0.2) / 0.5, 0, 1)
        g = (g / 255.0) ** 1.25 * 255 * luz * np.array([0.75, 0.88, 1.0], np.float32)
        c = fondo.copy()
        r = c[Y0 + DY:Y1 + DY, X0 + DX:X1 + DX]
        c[Y0 + DY:Y1 + DY, X0 + DX:X1 + DX] = r * (1 - a[..., None]) + g * a[..., None]
        k = suave(i / FPS, -1, 6)
        w = 800 - 70 * k
        s = W / w
        x0 = W - w
        y0 = 560 - 10 * k
        T = np.float32([[s, 0, -s * x0], [0, s, -s * (y0 - 130)]])
        z = cv2.warpAffine(c, T, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        out.append(np.clip(z * 1.12, 0, 255).astype(np.uint8))
    escribir(out, "p2_biscuit_noche.mp4")


# ---------- enchufe exterior ----------
def enchufe():
    foto = cv2.imread("catalogo/fotos-reales/tomacorriente-exterior/tomacorriente-exterior_real_1.png")
    e = foto.shape[1] / 700.0
    x = foto.astype(np.float32) / 255
    lum = x.mean(-1)
    base = (x * 0.45 + lum[..., None] * 0.55) ** 1.35 * np.array([0.62, 0.40, 0.31], np.float32)
    # LED: dos puntos verdes (coords en 700 px)
    leds = [(344, 309), (377, 309)]
    off = base.copy()
    for (lx, ly) in leds:
        a, b = int((lx - 7) * e), int((ly - 4) * e)
        c, d = int((lx + 7) * e), int((ly + 4) * e)
        off[b:d, a:c] = np.median(base[b - int(3 * e):b - int(1 * e), a:c], axis=(0, 1))
    off = off.astype(np.float32)
    verde = np.zeros(foto.shape[:2], np.float32)
    for (lx, ly) in leds:
        cv2.rectangle(verde, (int((lx - 4) * e), int((ly - 1.6) * e)), (int((lx + 4) * e), int((ly + 1.6) * e)), 1.0, -1)
    halo = cv2.GaussianBlur(verde, (0, 0), 4.0 * e)
    halo /= halo.max()
    cerca = cv2.GaussianBlur(verde, (0, 0), 0.6 * e)
    luz_v = (cerca[..., None] * np.array([0.55, 1.0, 0.45]) + halo[..., None] * np.array([0.08, 0.33, 0.07])).astype(np.float32)
    # luz cálida de las guirnaldas que llega desde la derecha cuando enciende
    yy, xx = np.mgrid[0:foto.shape[0], 0:foto.shape[1]].astype(np.float32)
    gr = np.clip((xx / e - 120) / 420, 0, 1)
    cal = (x ** 1.2 * np.array([0.16, 0.56, 0.88], np.float32)) * gr[..., None]
    cal = cal.astype(np.float32)
    out = []
    for i in range(int(4.6 * FPS)):
        t = i / FPS
        k = suave(t, 1.3, 1.45)
        kc = suave(t, 1.9, 2.5)
        img = off * (1 - 0.75 * gr[..., None] * kc) + luz_v * k + cal * kc * 0.9
        z = suave(t, -1, 6)
        w = (392 - 34 * z) * e
        s = W / w
        cx, cy = (322 + 4 * z) * e, (345 - 4 * z) * e
        T = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
        out.append(cv2.warpAffine(np.clip(img, 0, 1) * 255, T, (W, H), flags=cv2.INTER_LINEAR,
                                  borderMode=cv2.BORDER_REFLECT).astype(np.uint8))
    escribir(out, "p3_enchufe.mp4")


if __name__ == "__main__":
    que = sys.argv[1:] or ["casa", "biscuit", "enchufe"]
    for q in que:
        {"casa": casa, "biscuit": biscuit, "enchufe": enchufe}[q]()
