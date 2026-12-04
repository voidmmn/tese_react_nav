#!/usr/bin/env bash
ps -eo pid,comm,args | grep -E 'ign|ruby|component_cont|amcl|controller_se|planner_se|bt_navig|behavior_s|smoother|velocity_sm|waypoint|lifecycle|bellman|stay_alert|mission|metrics|anomaly|robot_state|parameter_br|static_tr|fake_scan|map_server|ros2' | grep -v -E 'grep|limpar.sh|gravar.sh|claude' | awk '{print $1}' | xargs -r kill -9 2>/dev/null
rm -f /dev/shm/fastrtps_* /dev/shm/sem.fastrtps_* 2>/dev/null
