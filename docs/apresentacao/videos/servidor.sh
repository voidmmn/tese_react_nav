#!/usr/bin/env bash
source /opt/ros/humble/setup.bash; source "$HOME/tese_ws/install/setup.bash"
export QT_QPA_PLATFORM=offscreen
exec ros2 launch tese_nav experimento.launch.py run_label:=$1 eta:=$2 enable_stay_alert:=$3 scenario:=$4 headless:=true rviz:=false "${@:5}"
