#!/usr/bin/env bash
# Recorta os trechos dos brutos e aplica a sobreposicao. Saida: clipe_A.mp4, clipe_B.mp4, clipe_C.mp4
set -e
D="$(cd "$(dirname "$0")" && pwd)"; B="$D/_brutos"; T="$D/_brutos/tmp"; mkdir -p "$T"
cort() { # nome ini dur
  ffmpeg -y -loglevel error -ss "$2" -t "$3" -i "$B/$1.mp4" -c:v libx264 -crf 14 -preset fast -pix_fmt yuv420p "$T/$1_cut.mp4"
}
sobre() { # nome ini cenario rotulo [args extras]
  local t0; t0=$(python3 -c "print(float(open('$B/$1.t0').read())+$2)")
  python3 "$D/sobrepor.py" "$T/$1_cut.mp4" "$B/$1.tele.csv" "$t0" "$B/$1.H.json" "$3" "$T/$1_ov.mp4" --rotulo-esq "$4" "${@:5}"
}
vel() { # entrada fator saida
  ffmpeg -y -loglevel error -i "$1" -vf "setpts=PTS/$2" -r 30 -an -c:v libx264 -crf 18 -preset slow -pix_fmt yuv420p -movflags +faststart "$3"
}
# A: reacao do Stay Alert (investigacao inicia em 148,6 s)
# A: a pose da telemetria diverge da posicao real no video (~3 m); o halo segue o robo rastreado no proprio video
python3 "$D/rastrear.py" "$B/videoA_E3.mp4" 98 165 20 "$T/A_pos.csv" 555 487 30
cort videoA_E3 143 20; sobre videoA_E3 143 default "Camada proposta, cenário default" --pos-px "$T/A_pos.csv" 143
vel "$T/videoA_E3_ov.mp4" 1 "$D/clipe_A.mp4"
# C: risco marginal (recuo em 13 s; a anomalia perto do risco nao e inspecionada)
cort videoC_CMw 7 36; sobre videoC_CMw 7 conflict_marginal "Risco marginal: velocidade 2x"
vel "$T/videoC_CMw_ov.mp4" 2 "$D/clipe_C.mp4"
# B: lado a lado, alinhado pelo 1o recuo (CONF 22,2 s; HEU 20,5 s)
cort videoB_CONF 16.2 30; sobre videoB_CONF 16.2 conflict "Camada proposta" --recorte 200 700
cort videoB_HEUc2 14.5 30; sobre videoB_HEUc2 14.5 conflict "Heurística genérica (HEU)" --recorte 200 700
ffmpeg -y -loglevel error -i "$T/videoB_CONF_ov.mp4" -i "$T/videoB_HEUc2_ov.mp4" -filter_complex "hstack=inputs=2" -c:v libx264 -crf 14 -pix_fmt yuv420p "$T/B_stack.mp4"
vel "$T/B_stack.mp4" 1.5 "$D/clipe_B.mp4"
ls -la "$D"/clipe_*.mp4
