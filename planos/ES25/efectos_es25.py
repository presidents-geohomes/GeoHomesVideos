#!/usr/bin/env python3
"""ES25 · ¿Dónde está el celular de Mariana?

Efectos locales (sin Higgsfield), a partir del banco:
  p1_bolso.mp4        f1-ent-llaves (Mariana revuelve el bolso) + Floyd dormido en su cama (f1-floyd-duerme)
  p3_dos_toques.mp4   f1-ins-interruptores: el dedo toca DOS veces y se enciende la luz del interruptor
  p5_suena_floyd.mp4  f1-floyd-levanta + celular que suena entre sus patas
  p7_floyd_duerme.mp4 f1-floyd-duerme de cerca
  portada_base.jpg    Floyd con cara de inocente
Uso: python3 planos/ES25/efectos_es25.py [p1 p3 p5 p7 portada]   (desde la raíz del repo)
"""
import os
import subprocess
import sys
import wave

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
T1 = "banco/tomas/f1/"
SR = 44100


def leer(ruta):
    cap = cv2.VideoCapture(ruta)
    fs = []
    while True:
        ok, f = cap.read()
        if not ok:
            return fs
        fs.append(f)


def escribir(frames, nombre, audio=None):
    sal = os.path.join(AQUI, nombre)
    tmp = sal + ".tmp.mp4"
    vw = cv2.VideoWriter(tmp, cv2.VideoWriter_fourcc(*"mp4v"), FPS, (W, H))
    for f in frames:
        vw.write(np.clip(f, 0, 255).astype(np.uint8))
    vw.release()
    cmd = ["ffmpeg", "-v", "error", "-y", "-i", tmp]
    if audio is not None:
        wv = sal + ".tmp.wav"
        with wave.open(wv, "wb") as w:
            w.setnchannels(1), w.setsampwidth(2), w.setframerate(SR)
            w.writeframes((np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes())
        cmd += ["-i", wv, "-c:a", "aac", "-b:a", "160k"]
    cmd += ["-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", sal]
    subprocess.run(cmd, check=True)
    os.remove(tmp)
    if audio is not None:
        os.remove(wv)


def recorte(f, cx, y0, w):
    """Ventana 9:16 de ancho w centrada en cx, con borde superior y0, ampliada a 1080x1920."""
    s = W / w
    x0 = float(np.clip(cx - w / 2, 0, W - w))
    y0 = float(np.clip(y0, 0, H - w * H / W))
    M = np.float32([[s, 0, -s * x0], [0, s, -s * y0]])
    g = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    b = cv2.GaussianBlur(g, (0, 0), 2.0)
    return cv2.addWeighted(g, 1.35, b, -0.35, 0)


def homografia(a, b, mascara=None, tipo="h"):
    """Lleva puntos de a -> b con ORB."""
    orb = cv2.ORB_create(4000, fastThreshold=5)
    ka, da = orb.detectAndCompute(cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), mascara)
    kb, db = orb.detectAndCompute(cv2.cvtColor(b, cv2.COLOR_BGR2GRAY), mascara)
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(da, db)
    m = sorted(m, key=lambda x: x.distance)[:700]
    pa = np.float32([ka[x.queryIdx].pt for x in m])
    pb = np.float32([kb[x.trainIdx].pt for x in m])
    if tipo == "s":
        M, ok = cv2.estimateAffinePartial2D(pa, pb, method=cv2.RANSAC, ransacReprojThreshold=2)
        M = np.vstack([M, [0, 0, 1]])
    else:
        M, ok = cv2.findHomography(pa, pb, cv2.RANSAC, 3)
    print("   inliers", int(ok.sum()), "de", len(m))
    return M


def vaiven(a, b, n):
    """Índices de ida y vuelta entre a y b."""
    ciclo = list(range(a, b)) + list(range(b, a, -1))
    return [ciclo[i % len(ciclo)] for i in range(n)]


def p1():
    ent = leer(T1 + "f1-ent-llaves.mp4")
    dor = leer(T1 + "f1-floyd-duerme.mp4")
    # solo lo fijo alrededor de la cama: pared, cuadro, piso, sofá
    mk = np.full((H, W), 255, np.uint8)
    mk[700:1480, 600:] = 0
    mk[:700] = 0
    mk[1120:1300, 200:590] = 0
    Hs = {}
    out = []
    base = homografia(dor[0], ent[0], mk)
    cama = np.zeros((H, W), np.float32)
    cv2.ellipse(cama, (410, 1238), (236, 136), 0, 0, 360, 1.0, -1)
    cv2.ellipse(cama, (560, 1264), (112, 62), 0, 0, 360, 1.0, -1)
    cama = cv2.GaussianBlur(cama, (0, 0), 7)
    n = int(4.0 * FPS)
    for k, i in enumerate(vaiven(0, 34, n)):
        if i not in Hs:
            Hs[i] = homografia(ent[0], ent[i], mk, "s") @ base
        d = cv2.warpPerspective(dor[min(k, 30)], Hs[i], (W, H), flags=cv2.INTER_CUBIC)
        m = cv2.warpPerspective(cama, Hs[i], (W, H))[..., None]
        f = ent[i].astype(np.float32) * (1 - m) + d.astype(np.float32) * m
        z = k / n
        out.append(recorte(np.clip(f, 0, 255).astype(np.uint8), 560 + 20 * z, 270 + 20 * z, 800 - 30 * z))
    escribir(out, "p1_bolso.mp4")


def p3():
    fs = leer("banco/insertos/f1/f1-ins-interruptores.mp4")
    seq = list(range(14, 40))                      # llega y toca
    seq += [40, 41, 42, 42, 42]
    seq += list(range(40, 27, -2))                 # se separa
    seq += [26, 26, 27]
    seq += list(range(28, 42, 2))                  # segundo toque
    t2 = len(seq) - 2
    seq += [42] * 8
    seq += list(range(41, 14, -2))                 # se retira
    total = int(4.0 * FPS)
    seq += [14, 12, 10, 8]
    seq += vaiven(1, 8, max(0, total - len(seq)))
    out = []
    led = (492, 1240)                             # bajo la tecla, en la placa
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    r = np.hypot(xx - led[0], yy - led[1])
    punto = np.clip((11 - r) / 3, 0, 1)
    halo = np.exp(-(r / 55) ** 2)
    for k, i in enumerate(seq[:total]):
        f = fs[i].astype(np.float32)
        e = float(np.clip((k - t2) / 4, 0, 1))
        tt = (k - t2) / FPS
        e *= 0.8 + 0.2 * np.cos(tt * 7) if tt > 0 else 1
        f = f * (1 - punto[..., None] * e) + np.float32([255, 225, 170]) * punto[..., None] * e
        f += halo[..., None] * np.float32([95, 55, 10]) * e
        out.append(np.clip(f, 0, 255).astype(np.uint8))
    # dos "clic" suaves
    au = np.zeros(int(SR * total / FPS))
    for k in (25, t2 - 1):
        a = int(k / FPS * SR)
        t = np.arange(int(0.05 * SR)) / SR
        c = (np.sin(2 * np.pi * 1900 * t) * 0.5 + np.random.default_rng(1).normal(0, 0.35, len(t))) * np.exp(-t * 140)
        au[a:a + len(t)] += c * 0.8
    escribir(out, "p3_dos_toques.mp4", au)


def timbre(seg):
    """Tono de llamada original: cuatro notas de marimba, cada 1.2 s."""
    au = np.zeros(int(SR * seg))
    for ini in np.arange(0.15, seg - 0.5, 1.2):
        for j, hz in enumerate((1046.5, 1318.5, 1568.0, 1318.5)):
            a = int((ini + j * 0.14) * SR)
            t = np.arange(min(int(0.4 * SR), len(au) - a)) / SR
            if len(t):
                au[a:a + len(t)] += (np.sin(2 * np.pi * hz * t) + 0.3 * np.sin(2 * np.pi * hz * 4 * t)
                                     * np.exp(-t * 20)) * np.exp(-t * 9) * 0.35
    return au


def p5():
    fs = leer(T1 + "f1-floyd-levanta.mp4")[46:]
    ref = fs[4]                                   # fotograma 50 del banco
    e, ox, oy = 1000 / 420, 150, 1130
    q = np.float32([(570, 338), (634, 336), (653, 424), (577, 428)]) / e + np.float32([ox, oy])
    mk = np.zeros((H, W), np.uint8)
    mk[1100:1420, 200:580] = 255                  # cama y cuerpo de Floyd
    # textura del celular (frontal), 4x para bordes limpios
    tw, th = 280, 560
    tel = np.zeros((th, tw, 3), np.float32)
    alfa = np.zeros((th, tw), np.float32)

    def redondo(img, x0, y0, x1, y1, r, c):
        cv2.rectangle(img, (x0 + r, y0), (x1 - r, y1), c, -1)
        cv2.rectangle(img, (x0, y0 + r), (x1, y1 - r), c, -1)
        for x, y in ((x0 + r, y0 + r), (x1 - r, y0 + r), (x0 + r, y1 - r), (x1 - r, y1 - r)):
            cv2.circle(img, (x, y), r, c, -1)
    redondo(alfa, 2, 2, tw - 3, th - 3, 38, 1.0)
    redondo(tel, 2, 2, tw - 3, th - 3, 38, (26, 22, 20))
    # boca abajo (nunca se ve la pantalla): espalda oscura, borde metálico y cámaras
    redondo(tel, 14, 14, tw - 15, th - 15, 30, (52, 52, 54))
    redondo(tel, 166, 396, tw - 34, th - 34, 26, (34, 28, 26))
    for cx, cy in ((198, 430), (198, 492)):
        cv2.circle(tel, (cx, cy), 19, (120, 112, 104), -1)
        cv2.circle(tel, (cx, cy), 13, (12, 10, 10), -1)
    base = cv2.getPerspectiveTransform(np.float32([(0, 0), (tw, 0), (tw, th), (0, th)]), q)
    out = []
    n = min(len(fs), int(3.5 * FPS))
    prev = np.eye(3)
    for k in range(n):
        M = homografia(ref, fs[k], mk, "s")
        prev = M if k == 0 else 0.5 * prev + 0.5 * M
        t = k / FPS
        fase = (t - 0.15) % 1.2
        suena = t > 0.15 and fase < 0.75
        p = (0.85 + 0.15 * np.sin(t * 38)) if suena else 0.12
        vib = np.float32([[1, 0, 0.7 * np.sin(t * 150) if suena else 0], [0, 1, 0], [0, 0, 1]])
        Hm = vib @ prev @ base
        A = cv2.GaussianBlur(cv2.warpPerspective(alfa, Hm, (W, H), flags=cv2.INTER_AREA), (0, 0), 0.9)[..., None]
        C = cv2.warpPerspective(tel, Hm, (W, H), flags=cv2.INTER_AREA, borderMode=cv2.BORDER_REPLICATE)
        f = fs[k].astype(np.float32)
        som = cv2.GaussianBlur(A[..., 0], (0, 0), 4)
        som = np.roll(som, 3, 0)[..., None]
        f *= 1 - 0.45 * som
        # luz de la pantalla que se escapa por los bordes, contra la cama
        for sg, am in ((2.2, 1.5), (9, 1.5), (24, 1.0)):
            f += cv2.GaussianBlur(A[..., 0], (0, 0), sg)[..., None] * np.float32([235, 190, 120]) * am * p * 0.62
        # brillo de la pantalla en el pecho y las patas
        c = (prev @ np.float32([*(q.mean(0) + np.float32([0, -22])), 1]))[:2]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        g = np.exp(-(((xx - c[0]) / 42) ** 2 + ((yy - c[1]) / 48) ** 2))[..., None]
        f += f * g * np.float32([1.0, 0.55, 0.25]) * p * 0.5
        f = f * (1 - A) + C * A
        z = k / n
        out.append(recorte(np.clip(f, 0, 255).astype(np.uint8), 348 - 4 * z, 815 + 35 * z, 490 - 35 * z))
    escribir(out, "p5_suena_floyd.mp4", timbre(n / FPS))


def p7():
    fs = leer(T1 + "f1-floyd-duerme.mp4")
    n = int(3.5 * FPS)
    out = [recorte(fs[40 + k], 370 - 5 * k / n, 760 + 45 * k / n, 600 - 60 * k / n) for k in range(n)]
    escribir(out, "p7_floyd_duerme.mp4")


def portada():
    f = leer(T1 + "f1-floyd-levanta.mp4")[100]
    cv2.imwrite(os.path.join(AQUI, "portada_base.jpg"), recorte(f, 325, 640, 600), [cv2.IMWRITE_JPEG_QUALITY, 95])


if __name__ == "__main__":
    for q in sys.argv[1:] or ["p1", "p3", "p5", "p7", "portada"]:
        print(q)
        {"p1": p1, "p3": p3, "p5": p5, "p7": p7, "portada": portada}[q]()
