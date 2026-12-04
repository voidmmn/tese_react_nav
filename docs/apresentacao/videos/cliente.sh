#!/usr/bin/env bash
source /opt/ros/humble/setup.bash
export IGN_IP=127.0.0.1 IGN_PARTITION=tese_sim MESA_GL_VERSION_OVERRIDE=4.5 MESA_GLSL_VERSION_OVERRIDE=450
exec ign gazebo -g --gui-config "$(dirname "$0")/gui_minimal.config"
