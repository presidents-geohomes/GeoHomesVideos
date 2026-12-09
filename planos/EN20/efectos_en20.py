#!/usr/bin/env python3
"""EN20 · Glitter everywhere. Who cleaned it up?

Efectos locales sobre tomas del banco (Higgsfield sin créditos el 2026-12-09):
  p1_brillantina.mp4   f2-coc-tareas (0-5 s) con brillantina en el piso (seguida con homografía)
  p3_brillantina_rev.mp4  la misma toma al revés (5 -> 1.5 s), con brillantina
  p5_aspiradora.mp4    f2-coc-tareas con la aspiradora robot cruzando el piso y quitando la brillantina

La aspiradora se recorta de banco/insertos/f2/f2-ins-aspiradora.mp4 (diseño aprobado, sin logo)
y se pega a escala (~33 cm: ~160-210 px según la profundidad del piso).
Uso: python3 planos/EN20/efectos_en20.py   (desde la raíz del repo)
"""
import math
import os
import subprocess

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
TOMA = "banco/tomas/f2/f2-coc-tareas.mp4"
INSERTO = "banco/insertos/f2/f2-ins-aspiradora.mp4"
W, H, FPS = 1080, 1920, 30
rng = np.random.default_rng(20)


def leer(ruta):
    cap = cv2.VideoCapture(ruta)
    fr = []
    while True:
        ok, f = cap.read()
        if not ok:
            break
        fr.append(f)
    return fr


def homografias(frames):
    """H_t: coordenadas del fotograma 0 -> fotograma t (sin usar la zona de Lily)."""
    orb = cv2.ORB_create(4000)
    mask = np.full((H, W), 255, np.uint8)
    mask[700:1450, 320:660] = 0  # Lily
    g0 = cv2.cvtColor(frames[0], cv2.COLOR_BGR2GRAY)
    k0, d0 = orb.detectAndCompute(g0, mask)
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    Hs = [np.eye(3)]
    prev = np.eye(3)
    for f in frames[1:]:
        g = cv2.cvtColor(f, cv2.COLOR_BGR2GRAY)
        k, d = orb.detectAndCompute(g, mask)
        m = sorted(bf.match(d0, d), key=lambda x: x.distance)[:800]
        p0 = np.float32([k0[x.queryIdx].pt for x in m])
        p1 = np.float32([k[x.trainIdx].pt for x in m])
        Hm, _ = cv2.findHomography(p0, p1, cv2.RANSAC, 3.0)
        if Hm is None:
            Hm = prev
        Hs.append(Hm)
        prev = Hm
    # suavizar (media móvil) para que nada tiemble
    arr = np.array(Hs)
    sm = arr.copy()
    for i in range(len(arr)):
        a, b = max(0, i - 3), min(len(arr), i + 4)
        sm[i] = arr[a:b].mean(axis=0)
    sm[0] = np.eye(3)
    return list(sm)


# ---------- brillantina ----------
COLORES = [(90, 215, 255), (245, 235, 235), (70, 60, 230), (110, 200, 70), (255, 255, 255), (60, 190, 245)]


def crear_brillantina(n=1700):
    # mancha irregular delante del taburete de Lily (varios montoncitos que se abren en abanico)
    centros = [(470, 1650, 190, 55), (640, 1700, 160, 45), (330, 1700, 120, 40), (560, 1610, 120, 30),
               (800, 1730, 110, 35)]
    pts = []
    while len(pts) < n:
        cx, cy, sx, sy = centros[rng.integers(len(centros))]
        x = rng.normal(cx, sx)
        y = rng.normal(cy, sy)
        if not (60 < x < 1060 and 1575 < y < 1775):
            continue
        c = rng.choice(len(COLORES), p=[0.34, 0.26, 0.12, 0.10, 0.08, 0.10])
        pts.append([x, y, c, rng.uniform(1.2, 2.7), rng.uniform(0, 6.28), rng.uniform(4, 9), True])
    return pts


def capa_brillantina(pts, t, capa):
    for x, y, c, r, ph, fq, vivo in pts:
        if not vivo:
            continue
        b = 0.45 + 0.55 * max(0.0, math.sin(ph + t * fq))
        col = tuple(int(v * (0.55 + 0.45 * b)) for v in COLORES[c])
        cv2.circle(capa, (int(x), int(y)), int(round(r)), col + (int(255 * (0.75 + 0.25 * b)),), -1, cv2.LINE_AA)
        if b > 0.95 and r > 1.9:  # destello en cruz
            L = int(r * 4)
            for dx, dy in ((L, 0), (0, L)):
                cv2.line(capa, (int(x - dx), int(y - dy)), (int(x + dx), int(y + dy)), (255, 255, 255, 200), 1, cv2.LINE_AA)


# ---------- aspiradora ----------
def recorte_aspiradora():
    f = leer(INSERTO)[0]
    m = np.zeros(f.shape[:2], np.uint8)
    cv2.ellipse(m, (555, 1010), (405, 135), 0, 0, 360, 255, -1)
    cv2.ellipse(m, (555, 1195), (405, 130), 0, 0, 360, 255, -1)
    cv2.rectangle(m, (150, 1010), (960, 1195), 255, -1)
    m = cv2.GaussianBlur(m, (7, 7), 0)
    x0, y0, x1, y1 = 140, 870, 970, 1335
    rgba = np.dstack([f[y0:y1, x0:x1], m[y0:y1, x0:x1]])
    return rgba


def ancho_en(y):
    return 157 * (y - 850) / 650.0


def pegar(capa, img, cx, cy, w):
    h = int(img.shape[0] * w / img.shape[1] * 1.12)  # vista un poco más alta (cámara más alta)
    w = int(w)
    s = cv2.resize(img, (w, h), interpolation=cv2.INTER_AREA)
    x0, y0 = int(cx - w / 2), int(cy - h * 0.62)
    # sombra
    sh = np.zeros((H, W), np.uint8)
    cv2.ellipse(sh, (int(cx), int(cy + h * 0.30)), (int(w * 0.52), int(h * 0.22)), 0, 0, 360, 110, -1)
    sh = cv2.GaussianBlur(sh, (31, 31), 0)
    a = sh.astype(np.float32) / 255.0
    capa[..., :3] = (capa[..., :3] * (1 - a[..., None])).astype(np.uint8)
    capa[..., 3] = np.maximum(capa[..., 3], sh)
    # robot
    xa, ya = max(0, x0), max(0, y0)
    xb, yb = min(W, x0 + w), min(H, y0 + h)
    if xb <= xa or yb <= ya:
        return
    sub = s[ya - y0:yb - y0, xa - x0:xb - x0]
    al = sub[..., 3:4].astype(np.float32) / 255.0
    dst = capa[ya:yb, xa:xb]
    dst[..., :3] = (sub[..., :3] * al + dst[..., :3] * (1 - al)).astype(np.uint8)
    dst[..., 3] = np.maximum(dst[..., 3], sub[..., 3])


def camino(t):
    """Posición (x, y) en coordenadas del fotograma 0. 0-5 s."""
    tramos = [(0.0, (1260, 1725)), (2.3, (230, 1712)), (2.9, (190, 1640)), (3.3, (260, 1598)), (5.0, (1300, 1608))]
    for (ta, pa), (tb, pb) in zip(tramos, tramos[1:]):
        if t <= tb:
            u = (t - ta) / (tb - ta)
            u = u * u * (3 - 2 * u) if ta in (2.3, 2.9) else u
            return pa[0] + (pb[0] - pa[0]) * u, pa[1] + (pb[1] - pa[1]) * u
    return tramos[-1][1]


def componer(frames, Hs, idxs, salida, brillo=True, aspiradora=False):
    pts = crear_brillantina()
    rob = recorte_aspiradora() if aspiradora else None
    tmp = salida + ".tmp.mp4"
    vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    for k, i in enumerate(idxs):
        t = k / FPS
        capa = np.zeros((H, W, 4), np.uint8)
        if aspiradora:
            cx, cy = camino(t)
            w = ancho_en(cy)
            for p in pts:  # la aspiradora (y sus cepillos) se lleva la brillantina
                if p[6] and ((p[0] - cx) / (w * 0.68)) ** 2 + ((p[1] - cy) / (w * 0.30)) ** 2 < 1:
                    p[6] = False
        if brillo:
            capa_brillantina(pts, t, capa)
        if aspiradora:
            pegar(capa, rob, cx, cy, w)
        cw = cv2.warpPerspective(capa, Hs[i], (W, H), flags=cv2.INTER_LINEAR)
        a = cw[..., 3:4].astype(np.float32) / 255.0
        out = (cw[..., :3] * a + frames[i] * (1 - a)).astype(np.uint8)
        vw.write(out)
    vw.release()
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-c:v", "libx264", "-crf", "17",
                    "-pix_fmt", "yuv420p", "-an", salida], check=True)
    os.remove(tmp)
    print("ok", salida, len(idxs) / FPS, "s")


def main():
    frames = leer(TOMA)
    Hs = homografias(frames)
    n = len(frames)
    componer(frames, Hs, list(range(n)), os.path.join(AQUI, "p1_brillantina.mp4"))
    componer(frames, Hs, list(range(n - 1, int(1.5 * FPS) - 1, -1)), os.path.join(AQUI, "p3_brillantina_rev.mp4"))
    componer(frames, Hs, list(range(n)), os.path.join(AQUI, "p5_aspiradora.mp4"), aspiradora=True)


if __name__ == "__main__":
    main()
