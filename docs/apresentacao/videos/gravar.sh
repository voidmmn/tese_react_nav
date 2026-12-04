#!/usr/bin/env bash
# Grava uma missao inteira no Gazebo: servidor headless (igual as baterias) + cliente GUI
# minimo + marcadores + camera de seguimento + captura ffmpeg da janela.
# Uso: gravar.sh NOME LABEL ETA SA CENARIO [args extras do launch, ex.: selection_mode:=nearest trigger_mode:=range]
# Saida: _brutos/NOME.mp4 e _brutos/NOME.csv (o CSV do experimento sai de results/).
set -o pipefail
D="$(cd "$(dirname "$0")" && pwd)"; R="$HOME/tese_ws/results"; O="$D/_brutos"
NOME=$1; LABEL=$2; ETA=$3; SA=$4; CEN=$5; shift 5
source /opt/ros/humble/setup.bash; source "$HOME/tese_ws/install/setup.bash"
export IGN_IP=127.0.0.1 IGN_PARTITION=tese_sim ROS_LOCALHOST_ONLY=1
"$D/limpar.sh"; sleep 4
nohup "$D/servidor.sh" "$LABEL" "$ETA" "$SA" "$CEN" "$@" > "$O/$NOME.servidor.log" 2>&1 &
sleep 8
nohup "$D/cliente.sh" > "$O/$NOME.cliente.log" 2>&1 &
sleep 25
WID=$(xwininfo -root -tree | grep '"Gazebo": ("ign-gazebo-gui"' | awk '{print $1}')
[ -z "$WID" ] && { echo "janela do Gazebo nao encontrada"; "$D/limpar.sh"; exit 1; }
cp "$D/H_fixa.json" "$O/$NOME.H.json"
python3 "$D/marcadores.py" "$CEN"
sleep 2
python3 "$D/telemetria.py" "$O/$NOME.tele.csv" > /dev/null 2>&1 &
TL=$!
sleep 2
date +%s.%N > "$O/$NOME.t0"
ffmpeg -y -loglevel error -f x11grab -draw_mouse 0 -framerate 30 -window_id "$WID" -i :0 \
  -vf "crop=1280:672:0:48" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p "$O/$NOME.mp4" < /dev/null &
FF=$!
INI=$(date +%s)
while :; do
  sleep 15
  [ "$(timeout 6 ros2 topic echo /mission/state --once 2>/dev/null | grep -oE 'COMPLETE' | head -1)" = "COMPLETE" ] && break
  [ $(( $(date +%s) - INI )) -gt 620 ] && { echo "timeout"; break; }
done
sleep 5
kill -INT $FF 2>/dev/null; wait $FF 2>/dev/null
kill -INT $TL 2>/dev/null; wait $TL 2>/dev/null
"$D/limpar.sh"; sleep 4
CSV=$(ls -t "$R"/metrics_${LABEL}_*.csv 2>/dev/null | head -1)
[ -n "$CSV" ] && mv "$CSV" "$O/$NOME.csv"
echo "pronto: $O/$NOME.mp4  csv=$([ -n "$CSV" ] && echo "$O/$NOME.csv" || echo nenhum)"
