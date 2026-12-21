#!/usr/bin/env python3
"""ES26 · ¿Por qué esta casa habla en susurros?

Efectos locales (sin Higgsfield), a partir del banco:
  p1_altavoz.mp4   f1-ins-altavoz pasado a madrugada, aro de luz tenue que respira
  p2_mariana.mp4   f1-cua-dormidos con el lado de Daniel vacío (almohadas de f1-cua-hecha)
  p4_altavoz.mp4   como p1, más cerca: el aro responde
  p5_floyd.mp4     f1-floyd-duerme pasado a madrugada
  p7_mariana.mp4   f1-cua-estira con un tono de "buenos días"
  portada_base.jpg altavoz de madrugada
Uso: python3 planos/ES26/efectos_es26.py [p1 p2 p4 p5 p7 portada]   (desde la raíz del repo)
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
    cmd += ["-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-movflags", "+faststart", sal]
    subprocess.run(cmd, check=True)
    os.remove(tmp)
    if audio is not None:
        os.remove(wv)


def recorte(f, cx, y0, w, nitidez=0.35):
    s = W / w
    x0 = float(np.clip(cx - w / 2, 0, W - w))
    y0 = float(np.clip(y0, 0, H - w * H / W))
    M = np.float32([[s, 0, -s * x0], [0, s, -s * y0]])
    g = cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)
    b = cv2.GaussianBlur(g, (0, 0), 2.0)
    return cv2.addWeighted(g, 1 + nitidez, b, -nitidez, 0)


def vaiven(a, b, n):
    ciclo = list(range(a, b)) + list(range(b, a, -1))
    return [ciclo[i % len(ciclo)] for i in range(n)]


def madrugada(f, fuerza=0.42, gama=1.45, calido=0.25):
    """Día -> madrugada: oscuro y azulado, con un poco del color cálido original."""
    x = (f.astype(np.float32) / 255) ** gama
    l = x @ np.float32([0.114, 0.587, 0.299])
    azul = l[..., None] * np.float32([1.42, 1.02, 0.74])
    y = azul * (1 - calido) + x * calido
    return np.clip(y * fuerza * 255, 0, 255)


def tono(seg, ini, vol, notas=(659.3, 880.0)):
    """Aviso original de dos notas, suave."""
    au = np.zeros(int(SR * seg))
    for j, hz in enumerate(notas):
        a = int((ini + j * 0.17) * SR)
        t = np.arange(int(0.9 * SR)) / SR
        t = t[:len(au) - a]
        au[a:a + len(t)] += vol * np.sin(2 * np.pi * hz * t) * np.exp(-t * 5) * np.clip(t / 0.02, 0, 1)
    return au


def halo(m, sg):
    """Desenfoque grande, calculado a 1/4 de tamaño para que sea rápido."""
    c = cv2.GaussianBlur(cv2.resize(m, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), sg / 4)
    return cv2.resize(c, (W, H), interpolation=cv2.INTER_LINEAR)


def altavoz(nombre, seg, ini, cx, y0, w0, w1, pulso, vol):
    fs = leer("banco/insertos/f1/f1-ins-altavoz.mp4")
    n = int(seg * FPS)
    out = []
    for k, i in enumerate(vaiven(ini, len(fs) - 2, n)):
        f = fs[i]
        # aro de luz: lo más claro del borde superior del altavoz
        m = np.zeros((H, W), np.float32)
        z = f[ARO[1]:ARO[3], ARO[0]:ARO[2]].astype(np.float32).min(2)
        m[ARO[1]:ARO[3], ARO[0]:ARO[2]] = np.clip((z - 218) / 25, 0, 1)
        m = cv2.GaussianBlur(m, (0, 0), 1.2)
        g = madrugada(f, 0.52, 1.4, 0.3)
        p = pulso(k / FPS)
        luz = np.float32([215, 240, 255])
        g = g * (1 - m[..., None]) + luz * m[..., None] * (0.35 + 0.65 * p)
        for sg, am in ((7, 0.5), (28, 1.0), (95, 2.4)):
            g += halo(m, sg)[..., None] * np.float32([150, 200, 235]) * am * p
        q = k / n
        out.append(recorte(np.clip(g, 0, 255).astype(np.uint8), cx, y0 + (w0 - w1) * q * 0.9, w0 + (w1 - w0) * q))
    if nombre:
        escribir(out, nombre, tono(seg, 0.35, vol))
    return out


ARO = (380, 700, 760, 900)


def respira(t):
    return 0.45 + 0.35 * np.sin(2 * np.pi * (t / 1.9 - 0.2))


def responde(t):
    if t < 0.35:
        return 0.15
    return 0.55 + 0.4 * abs(np.sin(t * 5.2)) * (0.6 + 0.4 * np.sin(t * 2.1))


def p1():
    altavoz("p1_altavoz.mp4", 4.0, 0, 540, 0, 1080, 980, respira, 0.10)


def p4():
    altavoz("p4_altavoz.mp4", 3.5, 20, 540, 330, 820, 720, responde, 0.10)


def cuarto():
    a = leer(T1 + "f1-cua-dormidos.mp4")[3]
    b = leer(T1 + "f1-cua-hecha.mp4")[0]
    g = lambda x: cv2.createCLAHE(4, (8, 8)).apply(cv2.cvtColor(x, cv2.COLOR_BGR2GRAY))
    s = cv2.SIFT_create(6000)
    (ka, da), (kb, db) = s.detectAndCompute(g(a), None), s.detectAndCompute(g(b), None)
    m = [x for x, y in cv2.BFMatcher().knnMatch(db, da, k=2) if x.distance < .75 * y.distance]
    M, _ = cv2.findHomography(np.float32([kb[x.queryIdx].pt for x in m]),
                              np.float32([ka[x.trainIdx].pt for x in m]), cv2.RANSAC, 4)
    e = cv2.warpPerspective(b, M, (W, H), flags=cv2.INTER_CUBIC).astype(np.float32)
    P = lambda pts: np.int32([(100 + x / 1.6, 800 + y / 1.6) for x, y in pts])
    # tela a luz de luna: sombras de los pliegues + tono azul medido en la foto de noche
    l = e @ np.float32([0.114, 0.587, 0.299])
    rel = np.clip(l / 205, 0, 1.15) ** 2.4
    muestra = a[P([(130, 300)])[0][1]:P([(130, 335)])[0][1], P([(150, 300)])[0][0]:P([(175, 300)])[0][0]]
    tela = np.median(muestra.reshape(-1, 3), 0).astype(np.float32)
    print("   tela", tela)
    xx = np.arange(W, dtype=np.float32)[None, :, None]
    luna = np.clip(0.95 + (xx - 180) / 620, 0.95, 1.5)
    noche = rel[..., None] * tela * luna * 1.25
    dura = np.zeros((H, W), np.float32)
    cv2.fillPoly(dura, [P([(119, 277), (180, 281), (270, 283), (350, 279), (410, 270), (454, 256), (464, 268), (476, 290), (478, 330), (470, 345), (500, 372), (530, 398),
                           (534, 420), (470, 438), (430, 520), (230, 535), (108, 515)])], 1.0)
    borde = cv2.GaussianBlur(dura, (0, 0), 1.3)
    suave = cv2.GaussianBlur(dura, (0, 0), 9)
    yy = np.arange(H, dtype=np.float32)[:, None]
    t = np.clip((yy - (800 + 425 / 1.6)) / 25, 0, 1)
    mk = (borde * (1 - t) + suave * t)[..., None]
    return a.astype(np.float32) * (1 - mk) + noche * mk


def p2():
    f = cuarto()
    n = int(3.5 * FPS)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # respiración: el hombro y el edredón de Mariana suben y bajan muy poco
    r = np.exp(-(((xx - 545) / 75) ** 2 + ((yy - 1050) / 50) ** 2))
    out = []
    for k in range(n):
        d = 1.6 * np.sin(2 * np.pi * k / FPS / 3.4) * r
        g = cv2.remap(f.astype(np.float32), xx, (yy + d).astype(np.float32), cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        g = np.clip(g * 1.25 + 3, 0, 255).astype(np.uint8)
        q = k / n
        out.append(recorte(g, 430 + 25 * q, 640 + 45 * q, 660 - 60 * q, 0.5))
    escribir(out, "p2_mariana.mp4")


def p5():
    fs = leer(T1 + "f1-floyd-duerme.mp4")
    n = int(3.0 * FPS)
    out = []
    for k in range(n):
        q = k / n
        g = madrugada(fs[40 + k], 0.62, 1.3, 0.55)
        out.append(recorte(np.clip(g, 0, 255).astype(np.uint8), 400 - 5 * q, 640 + 50 * q, 720 - 60 * q))
    escribir(out, "p5_floyd.mp4")


def p7():
    fs = leer(T1 + "f1-cua-estira.mp4")
    n = int(3.5 * FPS)
    escribir(fs[:n], "p7_mariana.mp4", tono(3.5, 0.3, 0.3, (659.3, 880.0, 1108.7)))


def portada():
    out = altavoz(None, 1.0, 0, 540, 150, 900, 900, lambda t: 0.95, 0)
    cv2.imwrite(os.path.join(AQUI, "portada_base.jpg"), out[10], [cv2.IMWRITE_JPEG_QUALITY, 95])


if __name__ == "__main__":
    for q in sys.argv[1:] or ["p1", "p2", "p4", "p5", "p7", "portada"]:
        print(q)
        {"p1": p1, "p2": p2, "p4": p4, "p5": p5, "p7": p7, "portada": portada}[q]()
