#!/usr/bin/env python3
"""EN23 · Mom hid the presents. So who found them?

Efectos locales (sin Higgsfield), a partir del set y del banco:
  regalos_capa.png    regalos (hechos en 3D: regalo_3d.py) detrás de las toallas de set/lavanderia.png
  p1_regalos.mp4      primer plano de las repisas con los regalos escondidos
  p2_sensor.mp4       sensor de movimiento (inserto) con la lavandería al fondo; su luz parpadea
  p3_emma_mostrador.mp4  Emma en el mostrador del hospital (foto aprobada de EN11, zoom lento)
  p5_biscuit.mp4      f2-lav-biscuit con los regalos en las repisas (seguidos con homografía)
  p7_regalos.mp4      las repisas otra vez, los regalos siguen en su sitio
Uso: python3 planos/EN23/efectos_en23.py [capa p1 p2 p3 p5 p7]   (desde la raíz del repo)
"""
import os
import subprocess
import sys

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
W, H, FPS = 1080, 1920, 30
SET = "familias/familia_2/set/lavanderia.png"
OX, OY = 900, 440  # origen del recorte de trabajo (a 2x) en la foto del set


def leer(ruta):
    cap, fs = cv2.VideoCapture(ruta), []
    while True:
        ok, f = cap.read()
        if not ok:
            return fs
        fs.append(cv2.resize(f, (W, H)) if f.shape[:2] != (H, W) else f)


def escribir(frames, nombre):
    sal = os.path.join(AQUI, nombre)
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", sal], stdin=subprocess.PIPE)
    for f in frames:
        p.stdin.write(np.clip(f, 0, 255).astype(np.uint8).tobytes())
    p.stdin.close()
    assert p.wait() == 0


def suave(t, a, b):
    k = float(np.clip((t - a) / (b - a), 0, 1))
    return k * k * (3 - 2 * k)


# ---------- capa de regalos ----------
def toallas(rec):
    """Máscara de las toallas (GrabCut con polígonos marcados a mano, coords a 2x)."""
    polis = [
        [(637, 425), (660, 402), (1095, 338), (1150, 348), (1212, 385), (1218, 505), (1095, 528), (645, 588), (637, 560)],
        [(210, 905), (235, 885), (525, 869), (600, 878), (655, 905), (652, 1027), (520, 1036), (212, 1054), (205, 1000)],
        [(727, 870), (745, 848), (1135, 816), (1200, 826), (1250, 860), (1252, 988), (1130, 1000), (730, 1022), (724, 960)],
    ]
    m = np.zeros(rec.shape[:2], np.float32)
    for p in polis:
        sol = np.zeros(rec.shape[:2], np.uint8)
        cv2.fillPoly(sol, [np.int32(p)], 1)
        g = np.full(sol.shape, cv2.GC_BGD, np.uint8)
        g[cv2.dilate(sol, np.ones((17, 17))) > 0] = cv2.GC_PR_BGD
        g[sol > 0] = cv2.GC_PR_FGD
        g[cv2.erode(sol, np.ones((19, 19))) > 0] = cv2.GC_FGD
        cv2.grabCut(rec, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
        r = ((g == 1) | (g == 3)).astype(np.uint8)
        r = cv2.morphologyEx(cv2.morphologyEx(r, cv2.MORPH_OPEN, np.ones((7, 7))), cv2.MORPH_CLOSE, np.ones((13, 13)))
        r &= cv2.dilate(sol, np.ones((7, 7)))
        r |= cv2.erode(sol, np.ones((9, 9)))
        m = np.maximum(m, r)
    return cv2.GaussianBlur(m, (0, 0), 1.3)


def capa():
    foto = cv2.imread(SET)
    rec = cv2.resize(foto[OY:OY + 680, OX:OX + 684], None, fx=2, fy=2, interpolation=cv2.INTER_CUBIC)
    h, w = rec.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    tapa = toallas(rec)
    # la planta y las tablas también quedan delante
    hsv = cv2.cvtColor(rec, cv2.COLOR_BGR2HSV)
    planta = ((hsv[..., 0] > 18) & (hsv[..., 1] > 120) & (hsv[..., 2] < 150)).astype(np.float32)
    planta[:, 535:] = 0
    planta[640:] = 0
    planta[:, :180] = 0
    planta = cv2.GaussianBlur(cv2.dilate(planta, np.ones((3, 3))), (0, 0), 1)
    tapa = np.maximum(tapa, planta)
    col, alfa = np.zeros((h, w, 3), np.float32), np.zeros((h, w), np.float32)
    sombra = np.zeros((h, w), np.float32)
    # (archivo, x izquierda de la caja, ancho de la caja, y de la base en su borde izquierdo, línea de repisa)
    lineas = {"alta": lambda x: 665 - 0.1341 * (x - 80), "baja": lambda x: 1066 - 0.0610 * (x - 80)}
    for nombre, x0, ancho, base, inc, rep in (("g_red", 735, 275, 548, -0.150, "alta"),
                                              ("g_green", 498, 182, 612, -0.145, "alta"),
                                              ("g_kraft", 318, 225, 968, -0.080, "baja")):
        g = cv2.imread(os.path.join(AQUI, nombre + ".png"), cv2.IMREAD_UNCHANGED).astype(np.float32)
        a = g[..., 3] / 255
        g3 = g[..., :3] * a[..., None]
        xs = np.where(a.max(0) > .5)[0]
        s = ancho / (xs[-1] - xs[0])
        yb = 605.0
        T = np.float32([[s, 0, x0 - s * xs[0]], [s * inc, s, base - s * yb - s * inc * xs[0]]])
        c = cv2.warpAffine(g3, T, (w, h), flags=cv2.INTER_AREA)
        m = cv2.warpAffine(a, T, (w, h), flags=cv2.INTER_AREA)
        corte = np.clip((lineas[rep](xx) - yy) / 2 + .5, 0, 1)
        m, c = m * corte, c * corte[..., None]
        # sombra suave sobre la pared, debajo de la tabla de arriba no cae
        sm = cv2.GaussianBlur(cv2.warpAffine(m, np.float32([[1, 0, 16], [0, 1, 10]]), (w, h)), (0, 0), 14) * corte
        sombra = np.maximum(sombra, sm * 0.42)
        tono = np.array([0.80, 0.92, 1.0], np.float32) * (0.86 if rep == "alta" else 0.72)
        col = col * (1 - m[..., None]) + c * tono
        alfa = alfa * (1 - m) + m
    # bajo la tabla de arriba no puede haber sombra encima de la madera
    madera = ((hsv[..., 0] > 8) & (hsv[..., 0] < 18) & (hsv[..., 1] > 125)).astype(np.float32)
    madera = cv2.GaussianBlur(cv2.morphologyEx(madera, cv2.MORPH_OPEN, np.ones((5, 5))), (0, 0), 1)
    sombra *= (1 - madera)
    libre = 1 - tapa
    sombra *= libre
    alfa *= libre
    col *= libre[..., None]
    # igual de suave que la foto
    col, alfa = cv2.GaussianBlur(col, (0, 0), 1.2), cv2.GaussianBlur(alfa, (0, 0), 1.2)
    # sombra negra + regalo encima -> una sola capa premultiplicada
    at = alfa + sombra * (1 - alfa)
    rgba = np.dstack([np.clip(col, 0, 255) / np.maximum(at, 1e-3)[..., None], at * 255])
    cv2.imwrite(os.path.join(AQUI, "regalos_capa.png"), np.clip(rgba, 0, 255).astype(np.uint8))


def set_con_regalos():
    """Foto del set con los regalos; devuelve también la capa en coords de la foto."""
    foto = cv2.imread(SET).astype(np.float32)
    c = cv2.imread(os.path.join(AQUI, "regalos_capa.png"), cv2.IMREAD_UNCHANGED).astype(np.float32)
    a = cv2.resize(c[..., 3] / 255, None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    rgb = cv2.resize(c[..., :3] * (c[..., 3:] / 255), None, fx=.5, fy=.5, interpolation=cv2.INTER_AREA)
    A = np.zeros(foto.shape[:2], np.float32)
    C = np.zeros_like(foto)
    A[OY:OY + 680, OX:OX + 684] = a
    C[OY:OY + 680, OX:OX + 684] = rgb
    return foto * (1 - A[..., None]) + C, C, A


def camara(img, t0, t1, seg):
    """Movimiento lento entre dos encuadres (cx, cy, ancho) en coords de la foto."""
    n = int(seg * FPS)
    for i in range(n):
        k = i / (n - 1)
        k = k * k * (3 - 2 * k) * .5 + k * .5
        cx, cy, an = [a + (b - a) * k for a, b in zip(t0, t1)]
        s = W / an
        T = np.float32([[s, 0, W / 2 - s * cx], [0, s, H / 2 - s * cy]])
        f = cv2.warpAffine(img, T, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
        yield f


def nitido(img):
    return np.clip(img + 0.5 * (img - cv2.GaussianBlur(img, (0, 0), 1.4)), 0, 255)


def p1():
    img = nitido(set_con_regalos()[0])
    escribir(camara(img, (1254, 860, 660), (1245, 815, 570), 4.5), "p1_regalos.mp4")
    g = list(camara(img, (1250, 700, 600), (1250, 700, 600), .07))[0]
    cv2.imwrite(os.path.join(AQUI, "portada_base.jpg"), np.clip(g, 0, 255).astype(np.uint8), [1, 95])


def p7():
    img = nitido(set_con_regalos()[0])
    escribir(camara(img, (1235, 735, 450), (1252, 820, 640), 4.5), "p7_regalos.mp4")


def p2():
    fs = leer("banco/insertos/f2/f2-ins-sensor-mov.mp4")
    foto = set_con_regalos()[0]
    # fondo: repisas y lavadoras desenfocadas
    Y0 = 860
    an = 634
    alto = int(an * (H - Y0 + 120) / 520)
    fondo = cv2.resize(foto[470:470 + alto, 1584 - an:1584], (520, H - Y0 + 120))
    fondo = cv2.GaussianBlur(fondo, (0, 0), 10)
    base = np.zeros((H, W, 3), np.float32)
    base[Y0 - 120:, :520] = fondo
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    out = []
    for i, f in enumerate(fs):
        t = i / FPS
        f = f.astype(np.float32)
        # borde de la pared blanca: se busca en la parte baja (pared clara vs. fondo)
        fila = cv2.GaussianBlur(f[1400:1800].mean((0, 2))[None], (0, 0), 1)[0]
        b = 440 + int(np.argmax(np.diff(fila[440:560])))
        m = np.clip((b + 4 - xx) / 3, 0, 1) * np.clip((yy - (Y0 - 90)) / 170, 0, 1)
        dx = -6 * t
        b2 = cv2.warpAffine(base, np.float32([[1.03, 0, dx], [0, 1.03, -20]]), (W, H), borderMode=cv2.BORDER_REPLICATE)
        x = f * (1 - m[..., None]) + b2 * m[..., None]
        # la luz roja parpadea dos veces
        k = max(suave(t, .5, .6) * (1 - suave(t, .95, 1.15)), suave(t, 1.4, 1.5) * (1 - suave(t, 1.9, 2.1)))
        cx, cy = 624 + (b - 500), 1062 + 2 * t
        r2 = (xx - cx) ** 2 + (yy - cy) ** 2
        halo = np.exp(-r2 / (2 * 24 ** 2)) * .40 + np.exp(-r2 / (2 * 8 ** 2)) * .6
        x = x * (1 - (halo * k)[..., None] * np.array([.75, .75, 0])) + (halo * k)[..., None] * np.array([10, 10, 60])
        out.append(x)
    escribir(out, "p2_sensor.mp4")


def p3():
    img = cv2.imread("planos/EN11/p3_emma_a_1.png").astype(np.float32)
    h, w = img.shape[:2]
    escribir(camara(img, (w / 2, h / 2, w), (w * .5, h * .52, w * .86), 4.5), "p3_emma_mostrador.mp4")


def p5():
    fs = leer("banco/tomas/f2/f2-lav-biscuit.mp4")
    foto = cv2.imread(SET)
    _, C, A = set_con_regalos()
    sift = cv2.SIFT_create(6000)
    e = W / foto.shape[1]
    base = cv2.resize(foto, None, fx=e, fy=e, interpolation=cv2.INTER_AREA)

    def puntos(img):
        g = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        m = np.zeros_like(g)
        m[240:980, 380:] = 255  # solo la pared de las repisas
        return sift.detectAndCompute(g, m)
    kb, db = puntos(base)
    Hs = []
    for f in fs:
        k, d = puntos(f)
        ms = cv2.BFMatcher().knnMatch(db, d, k=2)
        ok = [a for a, b in ms if a.distance < .75 * b.distance]
        M, ins = cv2.findHomography(np.float32([kb[a.queryIdx].pt for a in ok]),
                                    np.float32([k[a.trainIdx].pt for a in ok]), cv2.RANSAC, 2.5)
        Hs.append(M / M[2, 2])
    print("  inliers último:", int(ins.sum()))
    Hs = np.array(Hs)
    idx = np.arange(len(Hs))
    for a in range(3):      # suaviza el seguimiento (polinomio grado 4)
        for b in range(3):
            Hs[:, a, b] = np.polyval(np.polyfit(idx, Hs[:, a, b], 4), idx)
    E = np.diag([e, e, 1.0])
    out = []
    for f, M in zip(fs, Hs):
        T = M @ E
        a = cv2.warpPerspective(A, T, (W, H), flags=cv2.INTER_AREA)[..., None]
        c = cv2.warpPerspective(C, T, (W, H), flags=cv2.INTER_AREA)
        out.append(f * (1 - a) + c)
    escribir(out, "p5_biscuit.mp4")


if __name__ == "__main__":
    for q in sys.argv[1:] or ["capa", "p1", "p2", "p3", "p5", "p7"]:
        globals()[q]()
