#!/usr/bin/env bash
# camera de seguimento: acompanha o inspector_bot de cima/oblíqua. Uso: seguir.sh [dx dy dz]
export IGN_IP=127.0.0.1 IGN_PARTITION=tese_sim
DX=${1:--7}; DY=${2:-0}; DZ=${3:-9}
ign service -s /gui/follow --reqtype ignition.msgs.StringMsg --reptype ignition.msgs.Boolean --timeout 2000 --req 'data: "inspector_bot"' >/dev/null
ign service -s /gui/follow/offset --reqtype ignition.msgs.Vector3d --reptype ignition.msgs.Boolean --timeout 2000 --req "x: $DX y: $DY z: $DZ" >/dev/null
