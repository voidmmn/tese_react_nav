#!/usr/bin/env python3
"""Calibra a camera FIXA do Gazebo: desenha marcadores magenta em pontos conhecidos do chao,
captura a janela, acha os pixels e salva a homografia chao(x,y)->pixel em H.json.
Uso: calibrar.py WINDOW_ID SAIDA_H.json   (requer sim + cliente GUI rodando)
"""
import json
import subprocess
import sys

import cv2
import numpy as np

PONTOS = [(-12, -12), (14, -12), (14, 12), (-12, 12), (0, 0), (0, 15), (14, 0), (-12, 0)]
Z = 0.3


def marker(i, x, y, acao='ADD_MODIFY'):
    c = 'r: 1 g: 0 b: 1 a: 1'
    msg = (f'action: {acao} ns: "cal" id: {i} type: SPHERE '
           f'material {{ ambient {{ {c} }} diffuse {{ {c} }} emissive {{ {c} }} }} '
           f'scale {{ x: 0.7 y: 0.7 z: 0.7 }} pose {{ position {{ x: {x} y: {y} z: {Z} }} }}')
    subprocess.run(['ign', 'service', '-s', '/marker', '--reqtype', 'ignition.msgs.Marker',
                    '--reptype', 'ignition.msgs.Empty', '--timeout', '3000', '--req', msg],
                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def achar(wid):
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'x11grab', '-framerate', '30',
                    '-window_id', wid, '-i', ':0', '-vframes', '1', '-vf', 'crop=1280:672:0:48',
                    '/tmp/cal.png'], check=True)
    img = cv2.imread('/tmp/cal.png')
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    mask = cv2.inRange(hsv, (140, 120, 120), (170, 255, 255))
    n, _, stats, cent = cv2.connectedComponentsWithStats(mask)
    c = [(stats[i, cv2.CC_STAT_AREA], tuple(cent[i])) for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] > 10]
    return max(c)[1] if c else None


def main():
    wid, saida = sys.argv[1], sys.argv[2]
    src, dst = [], []
    for i, (x, y) in enumerate(PONTOS):
        marker(1, x, y)
        subprocess.run(['sleep', '1.5'])
        p = achar(wid)
        marker(1, x, y, 'DELETE_MARKER')
        print((x, y), '->', p)
        if p is not None:
            src.append((x, y)); dst.append(p)
    if len(src) < 4:
        sys.exit('calibracao falhou: menos de 4 pontos visiveis')
    H, _ = cv2.findHomography(np.array(src, np.float32), np.array(dst, np.float32), 0)
    proj = cv2.perspectiveTransform(np.array(src, np.float32).reshape(1, -1, 2), H)[0]
    err = np.linalg.norm(proj - np.array(dst), axis=1)
    print('pontos usados:', len(src), ' erro medio (px): %.2f  max: %.2f' % (err.mean(), err.max()))
    json.dump({'H': H.tolist(), 'src': src, 'dst': dst}, open(saida, 'w'))


if __name__ == '__main__':
    main()
