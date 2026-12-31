import cv2
import numpy as np

# Nombre de tu cuenta (Marca de agua antirrobo)
MARCA_CUENTA = "@tu_cuenta"

# Renderizamos al doble de resolución (2x) para suavizar bordes (Anti-aliasing)
SCALE = 2
W, H = 1080 * SCALE, 1920 * SCALE
OUT_W, OUT_H = 1080, 1920
fps = 30
duration = 6
total_frames = fps * duration

out = cv2.VideoWriter('reel_futbol.mp4', cv2.VideoWriter_fourcc(*'mp4v'), fps, (OUT_W, OUT_H))

# Colores en formato BGR (OpenCV)
CESPED_1 = (58, 128, 48)
CESPED_2 = (50, 115, 41)
LINEA = (235, 242, 235)
MORADO_GRANATE = (68, 24, 115)   # Color principal de tu marca
MORADO_BORDE = (130, 60, 190)
RIVAL_COLOR = (45, 45, 52)       # Gris antracita elegante
CONO_NARANJA = (20, 125, 255)
AMARILLO_MATERIAL = (30, 215, 255)

def linea_discontinua(img, pt1, pt2, color, grosor=6, hueco=35):
    dist = np.linalg.norm(pt2 - pt1)
    if dist == 0: return
    pts = []
    for i in np.arange(0, dist, hueco):
        r = i / dist
        x = int(pt1[0] * (1 - r) + pt2[0] * r)
        y = int(pt1[1] * (1 - r) + pt2[1] * r)
        pts.append((x, y))
    for i in range(0, len(pts) - 1, 2):
        cv2.line(img, pts[i], pts[i+1], color, grosor, cv2.LINE_AA)

def dibujar_escenario(img):
    # Césped con franjas suaves
    img[:] = CESPED_1
    franja = 240 * SCALE
    for i in range(0, H, franja):
        if (i // franja) % 2 == 0:
            cv2.rectangle(img, (0, i), (W, i + franja), CESPED_2, -1)

    # Líneas del campo (medio campo ofensivo estilo KnowTactic)
    margen = 90 * SCALE
    cv2.rectangle(img, (margen, 220 * SCALE), (W - margen, H - 160 * SCALE), LINEA, 8, cv2.LINE_AA)
    # Área grande y área pequeña arriba
    cv2.rectangle(img, (240 * SCALE, 220 * SCALE), (W - 240 * SCALE, 560 * SCALE), LINEA, 8, cv2.LINE_AA)
    cv2.rectangle(img, (380 * SCALE, 220 * SCALE), (W - 380 * SCALE, 350 * SCALE), LINEA, 8, cv2.LINE_AA)
    # Punto de penalti y semicírculo
    cv2.circle(img, (W // 2, 460 * SCALE), 10, LINEA, -1, cv2.LINE_AA)
    cv2.ellipse(img, (W // 2, 560 * SCALE), (160 * SCALE, 120 * SCALE), 0, 0, 180, LINEA, 8, cv2.LINE_AA)

    # Portería arriba con red sutil
    gx1, gx2 = 410 * SCALE, W - 410 * SCALE
    gy1, gy2 = 150 * SCALE, 220 * SCALE
    cv2.rectangle(img, (gx1, gy1), (gx2, gy2), (255, 255, 255), 10, cv2.LINE_AA)
    for rx in range(gx1, gx2, 30):
        cv2.line(img, (rx, gy1), (rx, gy2), (210, 210, 210), 2)
    for ry in range(gy1, gy2, 30):
        cv2.line(img, (gx1, ry), (gx2, ry), (210, 210, 210), 2)

    # Marca de agua centrada y abajo (sutil pero antirrobo)
    overlay = img.copy()
    cv2.putText(overlay, MARCA_CUENTA, (250 * SCALE, 1020 * SCALE), cv2.FONT_HERSHEY_DUPLEX, 3.2, (255, 255, 255), 6, cv2.LINE_AA)
    cv2.addWeighted(overlay, 0.16, img, 0.84, 0, img)
    cv2.putText(img, MARCA_CUENTA, (390 * SCALE, H - 70 * SCALE), cv2.FONT_HERSHEY_DUPLEX, 1.5, (230, 230, 230), 3, cv2.LINE_AA)

def dibujar_escalera(img, x, y, peldanos=6):
    ancho = 70 * SCALE
    paso = 55 * SCALE
    largo = peldanos * paso
    cv2.line(img, (x, y), (x, y + largo), AMARILLO_MATERIAL, 7, cv2.LINE_AA)
    cv2.line(img, (x + ancho, y), (x + ancho, y + largo), AMARILLO_MATERIAL, 7, cv2.LINE_AA)
    for i in range(peldanos + 1):
        py = y + i * paso
        cv2.line(img, (x, py), (x + ancho, py), AMARILLO_MATERIAL, 6, cv2.LINE_AA)

def dibujar_pica(img, x, y):
    # Sombra y base
    cv2.ellipse(img, (x + 8, y + 8), (18, 10), 0, 0, 360, (30, 70, 25), -1, cv2.LINE_AA)
    cv2.circle(img, (x, y), 16, (20, 20, 20), -1, cv2.LINE_AA)
    # Palo vertical amarillo/morado
    cv2.line(img, (x, y), (x, y - 95 * SCALE), AMARILLO_MATERIAL, 10, cv2.LINE_AA)
    cv2.line(img, (x, y - 55 * SCALE), (x, y - 75 * SCALE), MORADO_GRANATE, 10, cv2.LINE_AA)

def dibujar_cono(img, x, y):
    cv2.ellipse(img, (x + 6, y + 18), (32, 14), 0, 0, 360, (30, 70, 25), -1, cv2.LINE_AA)
    pts = np.array([[x, y - 34], [x - 30, y + 18], [x + 30, y + 18]], np.int32)
    cv2.fillPoly(img, [pts], CONO_NARANJA, cv2.LINE_AA)
    cv2.line(img, (x - 14, y - 5), (x + 14, y - 5), (255, 255, 255), 5, cv2.LINE_AA)

def dibujar_ficha(img, pos, numero, color_relleno, color_borde):
    x, y = int(pos[0]), int(pos[1])
    radio = 46 * SCALE
    # Sombra suave
    cv2.circle(img, (x + 10, y + 14), radio, (28, 68, 22), -1, cv2.LINE_AA)
    # Borde y relleno
    cv2.circle(img, (x, y), radio, color_borde, -1, cv2.LINE_AA)
    cv2.circle(img, (x, y), radio - 9, color_relleno, -1, cv2.LINE_AA)
    # Número centrado
    cv2.putText(img, str(numero), (x - 24, y + 24), cv2.FONT_HERSHEY_DUPLEX, 2.2, (255, 255, 255), 5, cv2.LINE_AA)

# Coordenadas escaladas del ejercicio (Coordinación en escalera + Pared + Definición)
j1_ini, j1_fin = np.array([250, 1450]) * SCALE, np.array([250, 1080]) * SCALE
j2_ini, j2_fin = np.array([680, 1020]) * SCALE, np.array([680, 1020]) * SCALE
j3_ini, j3_fin = np.array([420, 780]) * SCALE, np.array([520, 620]) * SCALE
defensa = np.array([540, 820]) * SCALE

for frame in range(total_frames):
    img = np.zeros((H, W, 3), dtype=np.uint8)
    dibujar_escenario(img)
    t = frame / total_frames

    # Material en el campo
    dibujar_escalera(img, 215 * SCALE, 1120 * SCALE, peldanos=5)
    dibujar_pica(img, 480 * SCALE, 860 * SCALE)
    dibujar_pica(img, 610 * SCALE, 860 * SCALE)
    dibujar_cono(img, 740 * SCALE, 1060 * SCALE)
    dibujar_cono(img, 360 * SCALE, 780 * SCALE)

    # Líneas guía discontinuas
    linea_discontinua(img, j1_fin, j2_ini, (210, 235, 210))
    linea_discontinua(img, j2_ini, j3_fin, (210, 235, 210))
    linea_discontinua(img, j3_fin, np.array([540, 230]) * SCALE, (255, 220, 180))

    # Movimiento suave (Ease-in-out)
    pos_j1 = j1_ini + (j1_fin - j1_ini) * min(t / 0.35, 1.0)
    pos_j2 = j2_ini
    pos_j3 = j3_ini + (j3_fin - j3_ini) * np.clip((t - 0.30) / 0.45, 0.0, 1.0)

    # Movimiento del balón: J1 pasa a J2 -> J2 filtra a J3 -> J3 chuta a gol
    if t < 0.35:
        pos_balon = pos_j1
    elif t < 0.55:
        p = (t - 0.35) / 0.20
        pos_balon = j1_fin + (j2_ini - j1_fin) * p
    elif t < 0.78:
        p = (t - 0.55) / 0.23
        pos_balon = j2_ini + (j3_fin - j2_ini) * p
    else:
        p = (t - 0.78) / 0.22
        pos_balon = j3_fin + (np.array([560, 210]) * SCALE - j3_fin) * p

    # Dibujar jugadores y defensa
    dibujar_ficha(img, defensa, "X", RIVAL_COLOR, (180, 180, 190))
    dibujar_ficha(img, pos_j1, 1, MORADO_GRANATE, MORADO_BORDE)
    dibujar_ficha(img, pos_j2, 2, MORADO_GRANATE, MORADO_BORDE)
    dibujar_ficha(img, pos_j3, 3, MORADO_GRANATE, MORADO_BORDE)

    # Dibujar balón con sombra
    bx, by = int(pos_balon[0]), int(pos_balon[1])
    cv2.circle(img, (bx + 6, by + 8), 22 * SCALE, (25, 60, 20), -1, cv2.LINE_AA)
    cv2.circle(img, (bx, by), 22 * SCALE, (20, 20, 20), -1, cv2.LINE_AA)
    cv2.circle(img, (bx, by), 18 * SCALE, (255, 255, 255), -1, cv2.LINE_AA)

    # Reducir resolución a 1080x1920 con filtro suave
    final_frame = cv2.resize(img, (OUT_W, OUT_H), interpolation=cv2.INTER_AREA)
    out.write(final_frame)

out.release()
print("Video v2 generado")
