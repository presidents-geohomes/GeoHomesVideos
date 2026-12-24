#!/usr/bin/env python3
"""ES27 · Fuga en plena Nochebuena… ¿y nadie fue al garaje?

Efectos locales (sin Higgsfield), a partir del banco:
  p2_sensor.mp4    f1-ins-sensor-agua con un charco que avanza desde la lavadora
                   y la luz del sensor que parpadea en rojo al tocarlo el agua
  p5_valvula.mp4   f1-ins-valvula: luz verde (abierta) que pasa a roja cuando la
                   palanca gira (cerrada)
  portada_base.jpg Mariana con el celular en la isla (f1-coc-celular)
  p3_aviso.mp4     f1-coc-celular (0-3.6 s): Mariana recibe el aviso
  p4_toque.mp4     f1-coc-celular (1.6-5 s) más cerca: Mariana toca el celular
Uso: python3 planos/ES27/efectos_es27.py [p2 p3p4 p5 portada]   (desde la raíz del repo)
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


def suave(t):
    t = float(np.clip(t, 0, 1))
    return t * t * (3 - 2 * t)


def p2():
    fs = leer("banco/insertos/f1/f1-ins-sensor-agua.mp4")
    n = len(fs)
    rng = np.random.default_rng(27)
    # forma del charco: ruido suave, fijo; avanza desde arriba a la izquierda (lavadora)
    ruido = cv2.GaussianBlur(rng.random((H // 8, W // 8)).astype(np.float32), (0, 0), 4)
    ruido = cv2.resize(ruido, (W, H), interpolation=cv2.INTER_CUBIC)
    ruido = (ruido - ruido.min()) / (ruido.max() - ruido.min())
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    origen = np.float32([60, 760])           # bajo la lavadora (arriba, izquierda)
    destino = np.float32([560, 1180])         # base del sensor
    eje = destino - origen
    largo = float(np.linalg.norm(eje))
    u = eje / largo
    rel_x, rel_y = xx - origen[0], yy - origen[1]
    a_lo_largo = rel_x * u[0] + rel_y * u[1]
    de_lado = np.abs(-rel_x * u[1] + rel_y * u[0])
    boton = (547, 978)
    cuerpo = np.zeros((H, W), np.float32)
    cv2.ellipse(cuerpo, (545, 1090), (208, 178), 0, 0, 360, 1, -1, cv2.LINE_AA)
    cuerpo = cv2.GaussianBlur(cuerpo, (0, 0), 2)
    out = []
    for i, f in enumerate(fs):
        t = i / FPS
        avance = suave((t - 0.1) / 1.4) * (largo + 160)
        ancho = 90 + 0.5 * np.clip(a_lo_largo, 0, None)
        dentro = (a_lo_largo < avance + (ruido - 0.5) * 90) & (de_lado < ancho * (0.55 + 0.6 * ruido))
        m0 = cv2.GaussianBlur(dentro.astype(np.float32), (0, 0), 9)
        m = m0 * (1 - cuerpo)
        x = f.astype(np.float32)
        # agua sobre cerámica: refleja (espejo borroso de la escena) y oscurece un poco
        espejo = cv2.GaussianBlur(cv2.flip(x, 0), (0, 0), 7)
        espejo = np.roll(espejo, 300, axis=0)
        mojado = x * 0.60 + espejo * 0.18
        y = x * (1 - m[..., None]) + mojado * m[..., None]
        borde = np.clip(m0 * (1 - m0) * 4, 0, 1) ** 2 * (1 - cuerpo)
        y = y + borde[..., None] * np.float32([28, 28, 30])
        destello = np.exp(-(((xx - 300) / 200) ** 2 + ((yy - 950) / 50) ** 2)) * m
        y = y + destello[..., None] * 80
        # luz del sensor: parpadea en rojo cuando el agua lo alcanza (~1.5 s)
        if t > 1.55:
            on = (int((t - 1.55) / 0.3) % 2) == 0
            if on:
                capa = np.zeros_like(y)
                cv2.ellipse(capa, boton, (44, 14), 0, 0, 360, (40, 40, 255), 5, cv2.LINE_AA)
                capa = cv2.GaussianBlur(capa, (0, 0), 4)
                halo = np.zeros_like(y)
                cv2.ellipse(halo, boton, (60, 22), 0, 0, 360, (30, 30, 230), -1, cv2.LINE_AA)
                halo = cv2.GaussianBlur(halo, (0, 0), 16)
                y = y + capa * 1.6 + halo * 0.45
        out.append(y)
    escribir(out, "p2_sensor.mp4")
    cv2.imwrite(os.path.join(AQUI, "p2_check.jpg"), np.clip(out[min(n - 1, 52)], 0, 255).astype(np.uint8))


def p5():
    fs = leer("banco/insertos/f1/f1-ins-valvula.mp4")
    out = []
    for i, f in enumerate(fs):
        t = i / FPS
        mezcla = 1 - suave((t - 2.05) / 0.3)    # 1 = verde, 0 = rojo
        if mezcla <= 0:
            out.append(f.astype(np.float32))
            continue
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        hh, ss, vv = cv2.split(hsv)
        roja = (((hh < 12) | (hh > 168)) & (ss > 110) & (vv > 150)).astype(np.float32)
        zona = np.zeros_like(roja)
        zona[590:680, 540:700] = 1
        roja = cv2.GaussianBlur(roja * zona, (0, 0), 2)
        verde = hsv.copy()
        verde[..., 0] = 62
        verde = cv2.cvtColor(verde, cv2.COLOR_HSV2BGR).astype(np.float32)
        k = (roja * mezcla)[..., None]
        out.append(f.astype(np.float32) * (1 - k) + verde * k)
    escribir(out, "p5_valvula.mp4")
    cv2.imwrite(os.path.join(AQUI, "p5_check_verde.jpg"), np.clip(out[15], 0, 255).astype(np.uint8))
    cv2.imwrite(os.path.join(AQUI, "p5_check_roja.jpg"), np.clip(out[-5], 0, 255).astype(np.uint8))


def recorte(f, cx, cy, z):
    M = cv2.getRotationMatrix2D((cx, cy), 0, z)
    M[0, 2] += W / 2 - cx
    M[1, 2] += H / 2 - cy
    return cv2.warpAffine(f, M, (W, H), flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REPLICATE)


def p3p4():
    """f1-coc-celular partido en dos planos: aviso (toma abierta) y orden (más cerca)."""
    fs = leer("banco/tomas/f1/f1-coc-celular.mp4")
    escribir([f.astype(np.float32) for f in fs[:108]], "p3_aviso.mp4")
    trozo = fs[48:]
    out = []
    for i, f in enumerate(trozo):
        z = 1.22 + 0.06 * i / max(1, len(trozo) - 1)
        out.append(recorte(f, 430, 980, z).astype(np.float32))
    escribir(out, "p4_toque.mp4")
    cv2.imwrite(os.path.join(AQUI, "p4_check.jpg"), np.clip(out[40], 0, 255).astype(np.uint8))


def portada():
    fs = leer("banco/tomas/f1/f1-coc-celular.mp4")
    cv2.imwrite(os.path.join(AQUI, "portada_base.jpg"), fs[45], [cv2.IMWRITE_JPEG_QUALITY, 95])


if __name__ == "__main__":
    for q in sys.argv[1:] or ["p2", "p3p4", "p5", "portada"]:
        {"p2": p2, "p3p4": p3p4, "p5": p5, "portada": portada}[q]()
