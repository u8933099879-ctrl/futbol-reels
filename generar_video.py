import cv2
import numpy as np

# Configuración del vídeo vertical (Reels 1080x1920)
width, height = 1080, 1920
fps = 30
duration = 5  # segundos
total_frames = fps * duration

out = cv2.VideoWriter('reel_futbol.mp4', cv2.VideoWriter_fourcc(*'mp4v'), fps, (width, height))

def dibujar_campo(img):
    # Fondo césped verde minimalista
    img[:] = (55, 135, 45)
    # Franjas de césped sutiles
    for i in range(0, height, 160):
        if (i // 160) % 2 == 0:
            cv2.rectangle(img, (0, i), (width, i + 160), (62, 145, 50), -1)
    # Líneas blancas del campo
    cv2.rectangle(img, (80, 200), (width - 80, height - 200), (255, 255, 255), 6)
    cv2.line(img, (80, height // 2), (width - 80, height // 2), (255, 255, 255), 6)
    cv2.circle(img, (width // 2, height // 2), 180, (255, 255, 255), 6)

# Posiciones iniciales y finales (Pared entre Jugador 1 y Jugador 2 hacia Jugador 3)
j1_ini, j1_fin = np.array([300, 1300]), np.array([300, 850])
j2_ini, j2_fin = np.array([750, 1050]), np.array([750, 1050])
j3_ini, j3_fin = np.array([350, 550]), np.array([450, 550])

for frame in range(total_frames):
    img = np.zeros((height, width, 3), dtype=np.uint8)
    dibujar_campo(img)
    t = frame / total_frames

    # Interpolación de movimientos de jugadores
    pos_j1 = (j1_ini + (j1_fin - j1_ini) * min(t * 1.5, 1.0)).astype(int)
    pos_j2 = j2_ini.astype(int)
    pos_j3 = (j3_ini + (j3_fin - j3_ini) * max((t - 0.5) * 2, 0.0)).astype(int)

    # Movimiento del balón en 3 fases: J1->J2, J2->J1 (pared), J1->J3
    if t < 0.35:
        p = t / 0.35
        pos_balon = (j1_ini + (j2_ini - j1_ini) * p).astype(int)
    elif t < 0.70:
        p = (t - 0.35) / 0.35
        pos_balon = (j2_ini + (j1_fin - j2_ini) * p).astype(int)
    else:
        p = (t - 0.70) / 0.30
        pos_balon = (j1_fin + (j3_fin - j1_fin) * p).astype(int)

    # Dibujar líneas guía de pase
    cv2.line(img, tuple(j1_ini), tuple(j2_ini), (200, 230, 200), 3)
    cv2.line(img, tuple(j2_ini), tuple(j1_fin), (200, 230, 200), 3)

    # Dibujar Conos (triángulos naranjas)
    for cx, cy in [(250, 1050), (800, 800)]:
        pts = np.array([[cx, cy-25], [cx-22, cy+20], [cx+22, cy+20]], np.int32)
        cv2.fillPoly(img, [pts], (0, 140, 255))

    # Dibujar Jugadores (Círculos azules con borde blanco y número)
    for idx, pos in enumerate([pos_j1, pos_j2, pos_j3], 1):
        cv2.circle(img, tuple(pos), 45, (255, 255, 255), -1)
        cv2.circle(img, tuple(pos), 38, (200, 80, 20), -1)
        cv2.putText(img, str(idx), (pos[0]-14, pos[1]+14), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (255, 255, 255), 4)

    # Dibujar Balón (Círculo amarillo/blanco pequeño)
    cv2.circle(img, tuple(pos_balon), 22, (0, 0, 0), -1)
    cv2.circle(img, tuple(pos_balon), 18, (0, 230, 255), -1)

    # Título arriba
    cv2.putText(img, "PARED Y DESMARQUE", (180, 130), cv2.FONT_HERSHEY_SIMPLEX, 1.8, (255, 255, 255), 5)

    out.write(img)

out.release()
print("Video generado con exito")
