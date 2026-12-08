#!/usr/bin/env python3
"""Localiza o robo no video bruto (sem sobreposicao) por subtracao de fundo.
Uso: rastrear.py BRUTO.mp4 INI FIM T_FUNDO SAIDA.csv [X Y R]   (tempos em s do video)
Usado quando a telemetria (pose estimada) nao coincide com a posicao real vista no Gazebo.
X Y R: circulo (px) a ignorar, onde o robo estava no quadro de fundo.
"""
import csv
import sys

import cv2
import numpy as np

raw, ini, fim, tbg, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
ign = tuple(map(float, sys.argv[6:9])) if len(sys.argv) >= 9 else None
cap = cv2.VideoCapture(raw)
fps = cap.get(5)
cap.set(cv2.CAP_PROP_POS_FRAMES, int(tbg * fps)); ok, bg = cap.read()
bg = cv2.GaussianBlur(cv2.cvtColor(bg, cv2.COLOR_BGR2GRAY), (3, 3), 0).astype(np.int16)
cap.set(cv2.CAP_PROP_POS_FRAMES, int(ini * fps))
rows, last = [], None
for k in range(int((fim - ini) * fps)):
    ok, fr = cap.read()
    if not ok:
        break
    g = cv2.GaussianBlur(cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY), (3, 3), 0).astype(np.int16)
    m = (np.abs(g - bg) > 28).astype(np.uint8)
    m[:60, :] = 0  # faixa superior (cenario ao fundo) nao tem o robo
    if ign:
        cv2.circle(m, (int(ign[0]), int(ign[1])), int(ign[2]), 0, -1)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((2, 2), np.uint8))
    n, lab, st, cen = cv2.connectedComponentsWithStats(m)
    cand = [(st[i, cv2.CC_STAT_AREA], cen[i]) for i in range(1, n) if 6 <= st[i, cv2.CC_STAT_AREA] <= 220]
    if cand:
        if last is not None:
            cand = [c for c in cand if np.hypot(*(c[1] - last)) < 25] or cand
            c = min(cand, key=lambda c: np.hypot(*(c[1] - last)))
        else:
            c = max(cand, key=lambda c: c[0])
        last = c[1]
        rows.append((ini + k / fps, float(c[1][0]), float(c[1][1])))
with open(out, 'w', newline='') as f:
    w = csv.writer(f); w.writerow(['t', 'px', 'py']); w.writerows(rows)
print(len(rows), 'quadros localizados de', int((fim - ini) * fps))
