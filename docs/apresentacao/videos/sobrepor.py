#!/usr/bin/env python3
"""Sobrepoe ao video do Gazebo: halo no robo + trilha, estado do Stay Alert e rotulos dos eventos.
Uso: sobrepor.py BRUTO.mp4 TELE.csv T0 H.json CENARIO SAIDA.mp4 [--rotulo-esq TEXTO] [--recorte X0 LARG] [--pos-px CSV INI]
T0 = instante de parede (s) em que o ffmpeg comecou a gravar (arquivo NOME.t0).
"""
import csv
import json
import subprocess
import sys

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, '/home/voidmmn/tese_ws/src/tese_nav')
from tese_nav.utils.scenarios import scenario_events  # noqa: E402

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
COR = {'PATROL': ((60, 200, 90), 'Patrulha'), 'INVESTIGATE': ((255, 150, 0), 'Investigando'),
       'AVOID': ((230, 40, 40), 'Recuo (risco)')}


def main():
    raw, tele, t0, hjson, cen, out = sys.argv[1:7]
    rotulo = sys.argv[sys.argv.index('--rotulo-esq') + 1] if '--rotulo-esq' in sys.argv else ''
    rec = None
    if '--recorte' in sys.argv:
        j = sys.argv.index('--recorte')
        rec = (int(sys.argv[j + 1]), int(sys.argv[j + 2]))
    import os
    pxs = None
    if '--pos-px' in sys.argv:  # posicao real no video (rastrear.py), em vez da telemetria
        j = sys.argv.index('--pos-px')
        ini = float(sys.argv[j + 2])
        pxs = np.array([(float(q['t']) - ini, float(q['px']), float(q['py'])) for q in csv.DictReader(open(sys.argv[j + 1]))])
    t0 = float(open(t0).read().strip()) if os.path.exists(t0) else float(t0)
    H = np.array(json.load(open(hjson))['H'])
    poses, modos = [], []
    for r in csv.DictReader(open(tele)):
        t = float(r['t_wall']) - t0
        if r['tipo'] == 'pose':
            poses.append((t, float(r['x']), float(r['y'])))
        elif r['tipo'] == 'modo':
            modos.append((t, r['texto']))
    poses = np.array(poses)
    def proj(x, y):
        p = cv2.perspectiveTransform(np.array([[[x, y]]], np.float32), H.astype(np.float32))[0, 0]
        return float(p[0]), float(p[1])
    an, rs = scenario_events(cen)
    fa, fb = ImageFont.truetype(FONT, 22), ImageFont.truetype(FONT, 18)
    cap = cv2.VideoCapture(raw)
    w, h = int(cap.get(3)), int(cap.get(4))
    wo = rec[1] if rec else w
    fps = cap.get(5) or 30.0
    enc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
                            '-s', f'{wo}x{h}', '-r', str(fps), '-i', '-', '-c:v', 'libx264', '-crf', '20',
                            '-preset', 'veryfast', '-pix_fmt', 'yuv420p', out], stdin=subprocess.PIPE)
    i = 0
    while True:
        ok, fr = cap.read()
        if not ok:
            break
        t = i / fps
        i += 1
        k = np.searchsorted(poses[:, 0], t) - 1 if len(poses) else -1
        modo = 'PATROL'
        for tm, m in modos:
            if tm <= t:
                modo = m
        cor, nome = COR.get(modo, COR['PATROL'])
        trilha = []
        if pxs is not None:
            sel = pxs[(pxs[:, 0] <= t) & (pxs[:, 0] > t - 45.0)]
            if len(sel):
                trilha = [(int(a), int(b)) for a, b in sel[:, 1:3]]
        elif len(poses):
            sel = poses[(poses[:, 0] <= t) & (poses[:, 0] > t - 45.0)]
            if len(sel) and t - sel[-1, 0] < 1.0:
                pp = cv2.perspectiveTransform(sel[None, :, 1:3].astype(np.float32), H.astype(np.float32))[0]
                trilha = [(int(a), int(b)) for a, b in pp]
        for ev, raio, col in ([(a, 1.5, (0, 120, 255) if a['type'] == 'thermal' else (255, 130, 40)) for a in an]
                              + [(r, 2.0, (40, 40, 220)) for r in rs]):
            ang = np.linspace(0, 2 * np.pi, 48)
            ring = np.array([proj(ev['x'] + raio * np.cos(q), ev['y'] + raio * np.sin(q)) for q in ang], np.int32)
            cv2.polylines(fr, [ring], True, col, 3, cv2.LINE_AA)
        if len(trilha) > 1:
            cv2.polylines(fr, [np.array(trilha, np.int32)], False, (255, 220, 120), 2, cv2.LINE_AA)
        if trilha:
            cv2.circle(fr, trilha[-1], 20, cor[::-1], 3, cv2.LINE_AA)
            cv2.circle(fr, trilha[-1], 3, cor[::-1], -1, cv2.LINE_AA)
        img = Image.fromarray(cv2.cvtColor(fr, cv2.COLOR_BGR2RGB))
        d = ImageDraw.Draw(img)
        for a in an:
            x, y = proj(a['x'], a['y'])
            txt = 'Anomalia ' + ('térmica' if a['type'] == 'thermal' else 'acústica')
            colo = any(abs(a['x'] - r['x']) < 1.0 and abs(a['y'] - r['y']) < 1.0 for r in rs)
            if colo:
                d.text((x, y - 80), txt, font=fb, fill=(20, 20, 20), anchor='mm', stroke_width=3, stroke_fill=(255, 255, 255))
            else:
                d.text((x, max(y - 46, 90)), txt, font=fb, fill=(20, 20, 20), anchor='mm', stroke_width=3, stroke_fill=(255, 255, 255))
        for r in rs:
            x, y = proj(r['x'], r['y'])
            colo = any(abs(a['x'] - r['x']) < 1.0 and abs(a['y'] - r['y']) < 1.0 for a in an)
            if colo:
                d.text((x - 105, y - 12), 'Risco', font=fb, fill=(160, 0, 0), anchor='rm', stroke_width=3, stroke_fill=(255, 255, 255))
            else:
                d.text((x, max(y - 46, 90)), 'Risco', font=fb, fill=(160, 0, 0), anchor='mm', stroke_width=3, stroke_fill=(255, 255, 255))
        if rec:
            img = img.crop((rec[0], 0, rec[0] + rec[1], h))
            d = ImageDraw.Draw(img)
        d.rounded_rectangle((16, 14, 330, 62), 10, fill=(255, 255, 255), outline=cor, width=4)
        d.ellipse((28, 28, 48, 48), fill=cor)
        d.text((60, 38), nome, font=fa, fill=(20, 20, 20), anchor='lm')
        if rotulo and rec:
            d.text((wo - 16, 24), rotulo, font=fa, fill=(20, 20, 20), anchor='ra', stroke_width=3, stroke_fill=(255, 255, 255))
        elif rotulo:
            d.text((16, h - 40), rotulo, font=fb, fill=(20, 20, 20), stroke_width=3, stroke_fill=(255, 255, 255))
        d.text((wo - 16, h - 14), 'Execução ilustrativa' if rec else 'Execução ilustrativa: Gazebo + sobreposição gráfica', font=fb,
               fill=(70, 70, 70), anchor='rd', stroke_width=3, stroke_fill=(255, 255, 255))
        enc.stdin.write(cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR).tobytes())
    enc.stdin.close()
    enc.wait()
    print('ok', out, i, 'quadros')


if __name__ == '__main__':
    main()
