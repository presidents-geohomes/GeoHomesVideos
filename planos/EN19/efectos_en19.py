#!/usr/bin/env python3
"""EN19 · efectos locales (Higgsfield sin créditos): tomas del banco editadas con OpenCV.
p2: termostato del banco con luz de noche (pared oscura, pantalla azul intacta).
p4: altavoz de la cocina de noche (recorte de f2-coc-noche) con el aro que se enciende.
p5: la chimenea de la sala se enciende sola (f2-sal-noche: apagada → llama + resplandor).
Uso: python3 planos/EN19/efectos_en19.py  (desde la raíz del repo)
"""
import subprocess, numpy as np, cv2, os

OUT = "planos/EN19"
FPS = 30

def leer(ruta):
    cap = cv2.VideoCapture(ruta); fr = []
    while True:
        ok, f = cap.read()
        if not ok: break
        fr.append(f)
    return fr

def escribir(frames, ruta):
    h, w = frames[0].shape[:2]
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
                          "-s", f"{w}x{h}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-crf", "17",
                          "-pix_fmt", "yuv420p", "-movflags", "+faststart", ruta], stdin=subprocess.PIPE)
    for f in frames: p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()

def suave(x):
    x = min(max(x, 0.0), 1.0); return x * x * (3 - 2 * x)

# ---------- p2: termostato de noche ----------
def p2():
    fr = leer("banco/insertos/f2/f2-ins-termostato.mp4")
    out = []
    for f in fr:
        g = f.astype(np.float32)
        # pared con luz de noche (curva que oscurece más los tonos claros); la pantalla conserva su brillo
        hsv = cv2.cvtColor(f, cv2.COLOR_BGR2HSV)
        pant = ((hsv[..., 1] > 60) & (hsv[..., 0] > 85) & (hsv[..., 0] < 135)).astype(np.float32)
        pant = cv2.dilate(pant, np.ones((25, 25), np.uint8))
        pant = cv2.GaussianBlur(pant, (0, 0), 15)[..., None] * 0.5
        n = g * 0.38
        n[..., 2] *= 1.1; n[..., 0] *= 0.88
        r = np.clip(n * (1 - pant) + g * 0.75 * pant, 0, 255).astype(np.uint8)
        # el numerito diminuto de la pantalla se difumina (no debe leerse texto raro)
        zona = r[470:550, 520:640]
        r[470:550, 520:640] = cv2.GaussianBlur(zona, (0, 0), 7)
        out.append(np.clip(r, 0, 255).astype(np.uint8))
    escribir(out, f"{OUT}/p2_termostato_noche.mp4")

# ---------- p4: altavoz de noche ----------
def p4():
    fr = leer("banco/tomas/f2/f2-coc-noche.mp4")
    x0, y0, w, h = 410, 560, 450, 800          # recorte 9:16 alrededor del altavoz
    cx, cy, rx, ry = 635, 945, 31, 7           # aro superior del altavoz (coordenadas originales)
    n = int(3.6 * FPS)
    out = []
    for i in range(n):
        f = fr[min(i, len(fr) - 1)].astype(np.float32)
        t = i / FPS
        k = suave((t - 0.35) / 0.4) * (0.75 + 0.25 * np.sin(2 * np.pi * 1.1 * max(t - 0.75, 0)))
        capa = np.zeros(f.shape[:2], np.float32)
        cv2.ellipse(capa, (cx, cy), (rx, ry), 0, 0, 360, 1.0, 3, cv2.LINE_AA)
        brillo = cv2.GaussianBlur(capa, (0, 0), 2.0) * 1.0 + cv2.GaussianBlur(capa, (0, 0), 9) * 2.2
        col = np.array([255, 235, 200], np.float32)  # blanco azulado (BGR)
        f = f + (brillo * k)[..., None] * col * 0.9
        c = f[y0:y0 + h, x0:x0 + w]
        c = np.clip(c, 0, 255).astype(np.uint8)
        c = cv2.resize(c, (1080, 1920), interpolation=cv2.INTER_LANCZOS4)
        # profundidad de campo: todo lo que no es el altavoz, desenfocado
        foco = np.zeros((1920, 1080), np.float32)
        fx, fy = int((cx - x0) * 1080 / w), int((cy + 38 - y0) * 1920 / h)
        cv2.ellipse(foco, (fx, fy), (150, 230), 0, 0, 360, 1.0, -1)
        foco = cv2.GaussianBlur(foco, (0, 0), 60)[..., None]
        bl = cv2.GaussianBlur(c, (0, 0), 9)
        c = c * foco + bl * (1 - foco)
        # primer plano oscuro: el frente de la isla y los taburetes casi no se ven
        yy = np.arange(1920, dtype=np.float32)[:, None, None]
        osc = 1 - 0.9 * np.clip((yy - 1130) / 160, 0, 1)
        c = np.clip(c * osc, 0, 255).astype(np.uint8)
        c = cv2.detailEnhance(c, sigma_s=4, sigma_r=0.08) if i == -1 else c
        out.append(c)
    escribir(out, f"{OUT}/p4_altavoz_noche.mp4")

# ---------- p5: la chimenea se enciende ----------
def p5():
    fr = leer("banco/tomas/f2/f2-sal-noche.mp4")
    bx0, by0, bx1, by1 = 447, 822, 560, 940     # interior de la chimenea
    oscuro = np.min(np.stack([f[by0:by1, bx0:bx1] for f in fr]), axis=0).astype(np.float32)
    oscuro = cv2.GaussianBlur(oscuro, (0, 0), 2) * 0.5
    mask = np.zeros(fr[0].shape[:2], np.float32)
    mask[by0 + 6:by1 - 4, bx0 + 6:bx1 - 6] = 1
    mask = cv2.GaussianBlur(mask, (0, 0), 3)[..., None]
    H, W = fr[0].shape[:2]
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    glow = np.exp(-(((xx - 503) / 260) ** 2 + ((yy - 900) / 210) ** 2))[..., None]
    calido = np.array([0.55, 0.85, 1.25], np.float32)
    out = []
    for i, f in enumerate(fr):
        t = i / FPS
        k = suave((t - 1.2) / 0.9)
        g = f.astype(np.float32)
        llama = g.copy()
        # llama más visible
        reg = llama[by0:by1, bx0:bx1]
        reg[:] = np.clip(reg * 1.0 + np.maximum(reg - 35, 0) * 2.2, 0, 255)
        apag = g.copy(); apag[by0:by1, bx0:bx1] = oscuro
        base = apag * (1 - mask * k) + llama * (mask * k)
        base = np.where(mask > 0, base, g * (1 - k) * 0.0 + g)
        # resplandor cálido en ladrillo, sala y piso
        base = base * (1 + glow * calido * 0.6 * k) * (0.88 + 0.12 * k)
        out.append(np.clip(base, 0, 255).astype(np.uint8))
    escribir(out, f"{OUT}/p5_chimenea_enciende.mp4")

if __name__ == "__main__":
    p2(); p4(); p5(); print("ok")
