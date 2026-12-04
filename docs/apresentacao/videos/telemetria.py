#!/usr/bin/env python3
"""Telemetria passiva para a sobreposicao do video: pose do robo no frame map (via TF),
modo do Stay Alert e eventos. So assina; nao publica nada. Saida: CSV com tempo de PAREDE.
Uso: telemetria.py SAIDA.csv   (encerra com SIGINT)
"""
import csv
import sys
import time

import rclpy
from rclpy.node import Node
from rclpy.time import Time
from std_msgs.msg import String
from tf2_ros import Buffer, TransformListener, TransformException


class Tele(Node):
    def __init__(self, path):
        super().__init__('telemetria_video')
        self.f = open(path, 'w', newline='')
        self.w = csv.writer(self.f)
        self.w.writerow(['t_wall', 'tipo', 'x', 'y', 'texto'])
        self.buf = Buffer()
        self.tl = TransformListener(self.buf, self)
        self.create_subscription(String, '/stay_alert/mode', self._mode, 10)
        self.create_subscription(String, '/stay_alert/event', self._event, 10)
        self.create_timer(0.1, self._tick)

    def _mode(self, m):
        self.w.writerow([f'{time.time():.3f}', 'modo', '', '', m.data])

    def _event(self, m):
        self.w.writerow([f'{time.time():.3f}', 'evento', '', '', m.data])

    def _tick(self):
        try:
            t = self.buf.lookup_transform('map', 'base_footprint', Time())
        except TransformException:
            return
        p = t.transform.translation
        self.w.writerow([f'{time.time():.3f}', 'pose', f'{p.x:.3f}', f'{p.y:.3f}', ''])
        self.f.flush()


def main():
    rclpy.init()
    n = Tele(sys.argv[1])
    try:
        rclpy.spin(n)
    except KeyboardInterrupt:
        pass
    n.f.close()


if __name__ == '__main__':
    main()
