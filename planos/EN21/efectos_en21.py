#!/usr/bin/env python3
"""EN21 · No rain in weeks. Who's watering Mom's tomatoes?

Efectos locales (Higgsfield sin créditos desde 2026-12-09):
  p2_huerto_seco.mp4    acercamiento lento al huerto (set/patio_trasero.png), riego apagado
  p4_riego_on.mp4       f2-pat-porche con los aspersores del huerto que se encienden (seguidos con ORB)
  p6_huerto_mojado.mp4  acercamiento al huerto: el riego termina, la tierra queda mojada y brillante
Los aspersores son emisores emergentes escondidos entre las plantas (no se ve ningún aparato con logo).
Uso: python3 planos/EN21/efectos_en21.py   (desde la raíz del repo)
"""
import os
import subprocess

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
FOTO = "familias/familia_2/set/patio_trasero.png"
TOMA = "banco/tomas/f2/f2-pat-porche.mp4"
COLOR = np.array([215, 238, 255], np.float32)  # BGR blanco cálido (contraluz)


class Aspersor:
    """Abanico de gotas con gravedad. Coordenadas en píxeles de 'referencia'."""

    def __init__(self, x, y, ang_min, ang_max, alto, escala, seed):
        self.x, self.y = x, y
        self.a0, self.a1 = np.radians(ang_min), np.radians(ang_max)
        self.alto, self.esc = alto, escala
        self.grosor = 2 if escala >= 0.9 else 1
        self.rng = np.random.default_rng(seed)
        self.g = 1500.0 * escala
        self.gotas = np.zeros((0, 5), np.float32)  # x, y, vx, vy, edad

    def paso(self, dt, caudal):
        n = int(self.rng.poisson(1800 * caudal * dt)) if caudal > 0 else 0
        if n:
            chorros = np.linspace(self.a0, self.a1, 8)
            ang = chorros[self.rng.integers(0, 8, n)] + self.rng.normal(0, 0.025, n)  # 90° = vertical
            h = self.alto * self.rng.uniform(0.85, 1.0, n) * max(caudal, 0.25)
            v = np.sqrt(2 * self.g * h) / np.maximum(np.sin(ang), 0.5)
            v *= self.rng.uniform(0.9, 1.1, n)
            nuevas = np.stack([np.full(n, self.x) + self.rng.normal(0, 2 * self.esc, n),
                               np.full(n, self.y), v * np.cos(ang), -v * np.sin(ang),
                               np.zeros(n)], 1).astype(np.float32)
            self.gotas = np.vstack([self.gotas, nuevas])
        g = self.gotas
        g[:, 0] += g[:, 2] * dt
        g[:, 1] += g[:, 3] * dt
        g[:, 3] += self.g * dt
        g[:, 4] += dt
        self.gotas = g[(g[:, 1] < self.y + 25 * self.esc) & (g[:, 4] < 1.6)]

    def dibujar(self, capa, niebla, T):
        """T: matriz 2x3 de referencia -> fotograma."""
        g = self.gotas
        if not len(g):
            return
        p = np.c_[g[:, 0], g[:, 1], np.ones(len(g))] @ T.T
        q = np.c_[g[:, 0] - g[:, 2] * 0.022, g[:, 1] - g[:, 3] * 0.022, np.ones(len(g))] @ T.T
        brillo = np.clip(1.0 - g[:, 4] / 1.6, 0.25, 1.0)
        for (x0, y0), (x1, y1), b in zip(p, q, brillo):
            cv2.line(capa, (int(x0), int(y0)), (int(x1), int(y1)), float(0.8 * b), self.grosor, cv2.LINE_AA)
        for (x0, y0), b in zip(p[::2], brillo[::2]):
            cv2.circle(niebla, (int(x0), int(y0)), 2 + self.grosor, float(0.07 * b), -1, cv2.LINE_AA)


def componer(base, capa, niebla):
    capa = cv2.GaussianBlur(capa, (0, 0), 0.8)
    niebla = cv2.GaussianBlur(niebla, (0, 0), 10)
    a = np.clip(capa + niebla, 0, 0.85)[..., None]
    out = base.astype(np.float32) * (1 - a) + COLOR * a
    return np.clip(out, 0, 255).astype(np.uint8)


def escribir(frames, salida):
    tmp = salida + ".tmp.mp4"
    vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    for f in frames:
        vw.write(f)
    vw.release()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c:v", "libx264", "-crf", "17",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", salida], check=True)
    os.remove(tmp)


# ---------- primer plano del huerto (foto del set, 1584x2816) ----------
def recorte(t, dur, w0, w1, c0, c1):
    """Matriz foto -> fotograma 1080x1920 para un recorte 9:16 que se acerca despacio."""
    k = t / dur
    k = k * k * (3 - 2 * k)
    w = w0 + (w1 - w0) * k
    cx = c0[0] + (c1[0] - c0[0]) * k
    cy = c0[1] + (c1[1] - c0[1]) * k
    s = W / w
    return np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])


def mascara_tierra(foto):
    hsv = cv2.cvtColor(foto, cv2.COLOR_BGR2HSV)
    poli = np.array([[936, 1905], [1584, 1890], [1584, 2005], [1330, 2030], [960, 1975]], np.int32)
    m = np.zeros(foto.shape[:2], np.uint8)
    cv2.fillPoly(m, [poli], 255)
    oscuro = (hsv[..., 2] < 95).astype(np.uint8) * 255
    m = cv2.bitwise_and(m, oscuro)
    return cv2.GaussianBlur(m.astype(np.float32) / 255, (0, 0), 3)


def primer_plano(salida, dur, caudal_fn, mojado_fn, w0, w1, c0, c1, seed):
    foto = cv2.imread(FOTO)
    tierra = mascara_tierra(foto)
    hojas = np.zeros(foto.shape[:2], np.float32)
    rng = np.random.default_rng(seed)
    # destellos de gotas sobre hojas y tierra cuando está mojado
    pts = np.c_[rng.uniform(1010, 1580, 160), rng.uniform(1800, 1950, 160)].astype(int)
    asps = [Aspersor(1090, 1965, 52, 82, 250, 1.0, seed),
            Aspersor(1510, 1975, 98, 128, 240, 1.0, seed + 1)]
    frames = []
    n = int(dur * FPS)
    # precalentar para que el chorro ya esté formado si empieza encendido
    if caudal_fn(0) > 0:
        for _ in range(45):
            for a in asps:
                a.paso(1 / FPS, caudal_fn(0))
    for i in range(n):
        t = i / FPS
        T = recorte(t, dur, w0, w1, c0, c1)
        m = mojado_fn(t)
        img = foto.astype(np.float32)
        if m > 0:
            img *= (1 - 0.32 * m * tierra)[..., None]
            hojas[:] = 0
            for (x, y) in pts:
                cv2.circle(hojas, (x, y), 2, 1.0, -1, cv2.LINE_AA)
            tw = 0.5 + 0.5 * np.sin(t * 9 + pts[:, 0] * 0.1)
            img = img + (cv2.GaussianBlur(hojas, (0, 0), 1.2) * 110 * m * float(tw.mean()))[..., None]
        base = cv2.warpAffine(np.clip(img, 0, 255).astype(np.uint8), T, (W, H),
                              flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT)
        capa = np.zeros((H, W), np.float32)
        niebla = np.zeros((H, W), np.float32)
        for a in asps:
            a.paso(1 / FPS, caudal_fn(t))
            a.dibujar(capa, niebla, T)
        frames.append(componer(base, capa, niebla))
    escribir(frames, salida)


# ---------- plano abierto del patio (toma del banco con acercamiento) ----------
def seguimiento(frames):
    orb = cv2.ORB_create(3000)
    g0 = cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY)
    k0, d0 = orb.detectAndCompute(g0, None)
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    Ts = []
    for f in frames:
        k, d = orb.detectAndCompute(cv2.cvtColor(f, cv2.COLOR_BGR2GRAY), None)
        m = sorted(bf.match(d0, d), key=lambda x: x.distance)[:600]
        p0 = np.float32([k0[x.queryIdx].pt for x in m])
        p1 = np.float32([k[x.trainIdx].pt for x in m])
        T, _ = cv2.estimateAffinePartial2D(p0, p1, method=cv2.RANSAC)
        Ts.append(T if T is not None else (Ts[-1] if Ts else np.float32([[1, 0, 0], [0, 1, 0]])))
    arr = np.array(Ts)
    k = 7
    sm = np.array([arr[max(0, i - k):i + k + 1].mean(0) for i in range(len(arr))])
    return sm.astype(np.float32)


def plano_abierto(salida):
    cap = cv2.VideoCapture(TOMA)
    frames = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        frames.append(f)
    Ts = seguimiento(frames)
    asps = [Aspersor(715, 1345, 52, 82, 125, 0.55, 7),
            Aspersor(1035, 1355, 98, 128, 120, 0.55, 8)]
    out = []
    for i, (f, T) in enumerate(zip(frames, Ts)):
        t = i / FPS
        caudal = float(np.clip((t - 1.0) / 0.6, 0, 1))
        capa = np.zeros((H, W), np.float32)
        niebla = np.zeros((H, W), np.float32)
        for a in asps:
            a.paso(1 / FPS, caudal)
            a.dibujar(capa, niebla, T)
        out.append(componer(f, capa, niebla))
    escribir(out, salida)


def main():
    if not os.path.exists(os.path.join(AQUI, "p4_riego_on.mp4")):
        plano_abierto(os.path.join(AQUI, "p4_riego_on.mp4"))
    primer_plano(os.path.join(AQUI, "p2_huerto_seco.mp4"), 4.0,
                 lambda t: 0.0, lambda t: 0.0, 760, 640, (1250, 1900), (1270, 1930), 21)
    primer_plano(os.path.join(AQUI, "p6_huerto_mojado.mp4"), 5.0,
                 lambda t: float(np.clip(1 - (t - 1.2) / 0.8, 0, 1)),
                 lambda t: float(np.clip(t / 1.5, 0, 1)), 640, 600, (1270, 1930), (1280, 1950), 22)


if __name__ == "__main__":
    main()
