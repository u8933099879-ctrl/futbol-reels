import cv2
import numpy as np
import wave

MARCA_CUENTA = "@focofutbol_training"

SCALE = 2
W, H = 1080 * SCALE, 1920 * SCALE
OUT_W, OUT_H = 1080, 1920
fps = 30
duration = 5.2
total_frames = int(fps * duration)

out = cv2.VideoWriter('reel_futbol.mp4', cv2.VideoWriter_fourcc(*'mp4v'), fps, (OUT_W, OUT_H))

# Estética propia: Césped natural limpio + Morado/Granate corporativo
CESPED_BASE = (56, 118, 50)
CESPED_FRANJA = (50, 108, 44)
LINEA = (232, 240, 232)
MORADO_GRANATE = (74, 20, 110)
MORADO_BRILLO = (165, 85, 215)
PORTERO_COLOR = (25, 165, 210)
RIVAL_OSCURO = (38, 38, 44)
CONO_NARANJA = (20, 130, 250)
AMARILLO_MAT = (30, 215, 250)

def generar_audio_organico(nombre_wav, duracion_seg, tiempos_golpeo, tiempo_gol):
    sr = 44100
    n = int(duracion_seg * sr)
    audio = np.zeros(n, dtype=np.float32)

    for tg in tiempos_golpeo:
        idx = int(tg * sr)
        dur = int(0.16 * sr)
        if idx + dur < n:
            t = np.linspace(0, 0.16, dur, False)
            f1 = 115 * np.exp(-35 * t) + 38
            f2 = 240 * np.exp(-50 * t) + 80
            cuerpo = 0.7 * np.sin(2 * np.pi * f1 * t) * np.exp(-26 * t)
            cuero = 0.3 * np.sin(2 * np.pi * f2 * t) * np.exp(-45 * t)
            aire = np.random.uniform(-0.18, 0.18, dur) * np.exp(-65 * t)
            audio[idx:idx + dur] += (cuerpo + cuero + aire) * 0.9

    idx_g = int(tiempo_gol * sr)
    dur_g = int(0.30 * sr)
    if idx_g + dur_g < n:
        t = np.linspace(0, 0.30, dur_g, False)
        red = np.random.uniform(-0.28, 0.28, dur_g) * np.exp(-12 * t)
        audio[idx_g:idx_g + dur_g] += red

    audio = np.clip(audio, -1.0, 1.0)
    with wave.open(nombre_wav, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes((audio * 32767).astype(np.int16).tobytes())

def linea_progresiva(img, pt1, pt2, progreso, color=(235, 245, 235)):
    if progreso <= 0: return
    fin_actual = pt1 + (pt2 - pt1) * min(progreso, 1.0)
    dist = np.linalg.norm(fin_actual - pt1)
    if dist < 5: return
    hueco = 24
    pts = [(int(pt1[0] * (1 - i/dist) + fin_actual[0] * (i/dist)),
            int(pt1[1] * (1 - i/dist) + fin_actual[1] * (i/dist))) for i in np.arange(0, dist, hueco)]
    for i in range(0, len(pts) - 1, 2):
        cv2.line(img, pts[i], pts[i+1], color, 3, cv2.LINE_AA)

def dibujar_escenario(img):
    img[:] = CESPED_BASE
    franja = 160 * SCALE
    for i in range(0, H, franja):
        if (i // franja) % 2 == 0:
            cv2.rectangle(img, (0, i), (W, i + franja), CESPED_FRANJA, -1)

    # Bandas corporativas discretas arriba y abajo
    cv2.rectangle(img, (0, 0), (W, 18 * SCALE), MORADO_GRANATE, -1)
    cv2.rectangle(img, (0, H - 18 * SCALE), (W, H), MORADO_GRANATE, -1)

    # Campo reglamentario limpio
    m = 70 * SCALE
    cv2.rectangle(img, (m, 175 * SCALE), (W - m, H - 135 * SCALE), LINEA, 4, cv2.LINE_AA)
    cv2.rectangle(img, (230 * SCALE, 175 * SCALE), (W - 230 * SCALE, 510 * SCALE), LINEA, 4, cv2.LINE_AA)
    cv2.rectangle(img, (385 * SCALE, 175 * SCALE), (W - 385 * SCALE, 295 * SCALE), LINEA, 4, cv2.LINE_AA)
    cv2.circle(img, (W // 2, 405 * SCALE), 6, LINEA, -1, cv2.LINE_AA)
    cv2.ellipse(img, (W // 2, 510 * SCALE), (135 * SCALE, 95 * SCALE), 0, 0, 180, LINEA, 4, cv2.LINE_AA)

    # Portería
    gx1, gx2 = 420 * SCALE, W - 420 * SCALE
    gy1, gy2 = 120 * SCALE, 175 * SCALE
    cv2.rectangle(img, (gx1, gy1), (gx2, gy2), (245, 245, 245), 6, cv2.LINE_AA)
    for rx in range(gx1, gx2, 22):
        cv2.line(img, (rx, gy1), (rx, gy2), (195, 200, 195), 2)
    for ry in range(gy1, gy2, 22):
        cv2.line(img, (gx1, ry), (gx2, ry), (195, 200, 195), 2)

    # Marca de agua centrada y abajo (@focofutbol_training)
    overlay = img.copy()
    cv2.putText(overlay, MARCA_CUENTA, (185 * SCALE, 1020 * SCALE), cv2.FONT_HERSHEY_DUPLEX, 2.0, (255, 255, 255), 4, cv2.LINE_AA)
    cv2.addWeighted(overlay, 0.14, img, 0.86, 0, img)
    cv2.putText(img, MARCA_CUENTA, (340 * SCALE, H - 58 * SCALE), cv2.FONT_HERSHEY_DUPLEX, 1.05, (235, 235, 235), 2, cv2.LINE_AA)

def dibujar_pica(img, x, y):
    cv2.circle(img, (x, y), 7, (25, 25, 25), -1, cv2.LINE_AA)
    cv2.line(img, (x, y), (x, y - 48 * SCALE), AMARILLO_MAT, 5, cv2.LINE_AA)
    cv2.line(img, (x, y - 26 * SCALE), (x, y - 36 * SCALE), MORADO_GRANATE, 5, cv2.LINE_AA)

def dibujar_seta(img, x, y, color=CONO_NARANJA):
    cv2.ellipse(img, (x + 2, y + 4), (13 * SCALE, 6 * SCALE), 0, 0, 360, (30, 65, 25), -1, cv2.LINE_AA)
    cv2.ellipse(img, (x, y), (13 * SCALE, 6 * SCALE), 0, 0, 360, color, -1, cv2.LINE_AA)

def dibujar_ficha(img, pos, numero, color_relleno, con_balon=False):
    x, y = int(pos[0]), int(pos[1])
    radio = 21 * SCALE
    if con_balon:
        cv2.circle(img, (x, y), radio + 12, MORADO_BRILLO, 3, cv2.LINE_AA)
    cv2.circle(img, (x + 4, y + 6), radio, (30, 65, 25), -1, cv2.LINE_AA)
    cv2.circle(img, (x, y), radio, (255, 255, 255), -1, cv2.LINE_AA)
    cv2.circle(img, (x, y), radio - 4, color_relleno, -1, cv2.LINE_AA)
    txt = str(numero)
    offset_x = 11 if len(txt) == 1 else 20
    cv2.putText(img, txt, (x - offset_x, y + 11), cv2.FONT_HERSHEY_DUPLEX, 1.05, (255, 255, 255), 3, cv2.LINE_AA)

# Audio sincronizado con 5 toques de pase/remate + gol
generar_audio_organico('sonido_pases.wav', duration, [0.40, 1.35, 2.25, 3.25, 4.30], 4.95)

# Circuito complejo: 7 atacantes + 2 rivales + 1 portero
p5_ini, p5_fin = np.array([380, 1520]) * SCALE, np.array([420, 1380]) * SCALE
p6_ini, p6_fin = np.array([540, 1260]) * SCALE, np.array([480, 1140]) * SCALE
p8_ini, p8_fin = np.array([340, 1080]) * SCALE, np.array([440, 920]) * SCALE
p7_ini, p7_fin = np.array([860, 960]) * SCALE, np.array([880, 420]) * SCALE
p9_ini, p9_fin = np.array([560, 660]) * SCALE, np.array([470, 360]) * SCALE
p10_ini, p10_fin = np.array([320, 740]) * SCALE, np.array([580, 430]) * SCALE
p11_ini, p11_fin = np.array([180, 880]) * SCALE, np.array([240, 520]) * SCALE

d1_ini, d1_fin = np.array([460, 1020]) * SCALE, np.array([450, 980]) * SCALE
d2_ini, d2_fin = np.array([640, 620]) * SCALE, np.array([530, 440]) * SCALE
gk_ini, gk_fin = np.array([500, 195]) * SCALE, np.array([585, 195]) * SCALE

for frame in range(total_frames):
    img = np.zeros((H, W, 3), dtype=np.uint8)
    dibujar_escenario(img)
    t = frame / total_frames

    for sx, sy in [(380, 1550), (540, 1290), (310, 1080), (860, 990), (880, 390)]:
        dibujar_seta(img, sx * SCALE, sy * SCALE)
    dibujar_pica(img, 760 * SCALE, 760 * SCALE)
    dibujar_pica(img, 760 * SCALE, 580 * SCALE)
    dibujar_pica(img, 420 * SCALE, 820 * SCALE)

    pos_5 = p5_ini + (p5_fin - p5_ini) * np.clip(t / 0.15, 0.0, 1.0)
    pos_6 = p6_ini + (p6_fin - p6_ini) * np.clip((t - 0.15) / 0.25, 0.0, 1.0)
    pos_8 = p8_ini + (p8_fin - p8_ini) * np.clip((t - 0.20) / 0.30, 0.0, 1.0)
    pos_7 = p7_ini + (p7_fin - p7_ini) * np.clip((t - 0.35) / 0.45, 0.0, 1.0)
    pos_9 = p9_ini + (p9_fin - p9_ini) * np.clip((t - 0.45) / 0.38, 0.0, 1.0)
    pos_10 = p10_ini + (p10_fin - p10_ini) * np.clip((t - 0.48) / 0.36, 0.0, 1.0)
    pos_11 = p11_ini + (p11_fin - p11_ini) * np.clip((t - 0.40) / 0.45, 0.0, 1.0)

    pos_d1 = d1_ini + (d1_fin - d1_ini) * np.clip((t - 0.15) / 0.30, 0.0, 1.0)
    pos_d2 = d2_ini + (d2_fin - d2_ini) * np.clip((t - 0.50) / 0.35, 0.0, 1.0)
    pos_gk = gk_ini + (gk_fin - gk_ini) * np.clip((t - 0.65) / 0.30, 0.0, 1.0)

    linea_progresiva(img, p5_fin, p6_ini, (t - 0.08) / 0.18)
    linea_progresiva(img, p6_ini, p8_fin, (t - 0.26) / 0.17)
    linea_progresiva(img, p8_fin, p6_fin, (t - 0.43) / 0.19)
    linea_progresiva(img, p6_fin, p7_fin, (t - 0.62) / 0.20)
    linea_progresiva(img, p7_fin, p10_fin, (t - 0.82) / 0.10)

    b5 = b6 = b8 = b7 = b10 = False
    if t < 0.08:
        pos_balon = pos_5
        b5 = True
    elif t < 0.26:
        p = (t - 0.08) / 0.18
        pos_balon = p5_fin + (p6_ini - p5_fin) * p
    elif t < 0.43:
        p = (t - 0.26) / 0.17
        pos_balon = p6_ini + (p8_fin - p6_ini) * p
    elif t < 0.62:
        p = (t - 0.43) / 0.19
        pos_balon = p8_fin + (p6_fin - p8_fin) * p
    elif t < 0.82:
        p = (t - 0.62) / 0.20
        pos_balon = p6_fin + (pos_7 - p6_fin) * p
    elif t < 0.92:
        p = (t - 0.82) / 0.10
        pos_balon = p7_fin + (p10_fin - p7_fin) * p
    else:
        p = (t - 0.92) / 0.08
        pos_balon = p10_fin + (np.array([485, 155]) * SCALE - p10_fin) * p

    dibujar_ficha(img, pos_gk, 1, PORTERO_COLOR)
    dibujar_ficha(img, pos_d1, 4, RIVAL_OSCURO)
    dibujar_ficha(img, pos_d2, 2, RIVAL_OSCURO)

    dibujar_ficha(img, pos_5, 5, MORADO_GRANATE, b5)
    dibujar_ficha(img, pos_6, 6, MORADO_GRANATE, b6)
    dibujar_ficha(img, pos_8, 8, MORADO_GRANATE, b8)
    dibujar_ficha(img, pos_7, 7, MORADO_GRANATE, b7)
    dibujar_ficha(img, pos_9, 9, MORADO_GRANATE)
    dibujar_ficha(img, pos_10, 10, MORADO_GRANATE, b10)
    dibujar_ficha(img, pos_11, 11, MORADO_GRANATE)

    bx, by = int(pos_balon[0]), int(pos_balon[1])
    cv2.circle(img, (bx + 3, by + 4), 10 * SCALE, (30, 70, 25), -1, cv2.LINE_AA)
    cv2.circle(img, (bx, by), 10 * SCALE, (20, 20, 20), -1, cv2.LINE_AA)
    cv2.circle(img, (bx, by), 7 * SCALE, (255, 255, 255), -1, cv2.LINE_AA)

    final_frame = cv2.resize(img, (OUT_W, OUT_H), interpolation=cv2.INTER_AREA)
    out.write(final_frame)

out.release()
print("Circuito v5 @focofutbol_training generado")
