cd /root/v3/city; while pgrep -f "bash queue.sh" >/dev/null; do sleep 3; done
bash go.sh city 2160 1350 28 G; MASK=1 python3 s_city.py 2160 1350 3 /root/v3/city/M_city.exr > /tmp/f/mlog_city 2>&1
python3 develop.py city G_city.exr /home/claude/site4/img /tmp/f/F_city.jpg && echo "$(date +%H:%M) done city2" >> /tmp/f/queue.log
