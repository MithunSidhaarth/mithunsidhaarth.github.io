cd /root/v3/city; while pgrep -f "bash q3.sh" >/dev/null; do sleep 3; done
BORDER=0,.5 python3 s_wall.py 3840 2400 12 /root/v3/city/U_wall_L.exr > /tmp/f/log_wL 2>&1
BORDER=.5,1 python3 s_wall.py 3840 2400 12 /root/v3/city/U_wall_R.exr > /tmp/f/log_wR 2>&1
cp U_wall_L.json U_wall.json
python3 develop.py wall U_wall.exr /home/claude/site4/img /tmp/f/U_wall.jpg && echo "$(date +%H:%M) done wall" >> /tmp/f/q3.log
