#!/usr/bin/env python3
"""Desenha no Gazebo (MarkerManager) as anomalias e os riscos de um cenario.

Os eventos do experimento sao oraculos (nao existem como modelos no mundo); este
script so os torna visiveis para a gravacao. Nao toca no mundo nem no experimento.
As posicoes vem de tese_nav.utils.scenarios (fonte unica dos cenarios).

Uso: marcadores.py CENARIO [--limpar]
Requer IGN_PARTITION=tese_sim IGN_IP=127.0.0.1 (mesmo do servidor).
"""
import subprocess
import sys

sys.path.insert(0, '/home/voidmmn/tese_ws/src/tese_nav')
from tese_nav.utils.scenarios import scenario_events  # noqa: E402


def srv(msg):
    subprocess.run(
        ['ign', 'service', '-s', '/marker', '--reqtype', 'ignition.msgs.Marker',
         '--reptype', 'ignition.msgs.Empty', '--timeout', '3000', '--req', msg],
        check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def shape(mid, kind, x, y, z, sx, sy, sz, rgba, text=None):
    r, g, b, a = rgba
    col = f'r: {r} g: {g} b: {b} a: {a}'
    msg = (f'action: ADD_MODIFY ns: "tese" id: {mid} type: {kind} '
           f'material {{ ambient {{ {col} }} diffuse {{ {col} }} emissive {{ {col} }} }} '
           f'scale {{ x: {sx} y: {sy} z: {sz} }} '
           f'pose {{ position {{ x: {x} y: {y} z: {z} }} }}')
    if text:
        msg += f' text: "{text}"'
    srv(msg)


def main():
    cen = sys.argv[1]
    if '--limpar' in sys.argv:
        srv('action: DELETE_ALL ns: "tese"')
        return
    anomalias, riscos = scenario_events(cen)
    mid = 1
    for a in anomalias:
        cor = (1.0, 0.35, 0.0, 0.85) if a['type'] == 'thermal' else (0.1, 0.5, 1.0, 0.85)
        nome = 'Anomalia termica' if a['type'] == 'thermal' else 'Anomalia acustica'
        shape(mid, 'SPHERE', a['x'], a['y'], 1.0, 1.0, 1.0, 1.0, cor)
        shape(mid + 1, 'TEXT', a['x'], a['y'], 2.6, 0.7, 0.7, 0.7, (0, 0, 0, 1), nome)
        mid += 2
    for h in riscos:
        shape(mid, 'CYLINDER', h['x'], h['y'], 0.9, 1.4, 1.4, 1.8, (0.85, 0.0, 0.0, 0.8))
        shape(mid + 1, 'TEXT', h['x'], h['y'], 2.6, 0.7, 0.7, 0.7, (0.6, 0, 0, 1), 'Risco')
        mid += 2


if __name__ == '__main__':
    main()
