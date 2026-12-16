cd /root/v3/city
while pgrep -f person2.sh >/dev/null; do sleep 3; done
unset FIGURE KICK BORDER; export HAIR=30000
export HAIR=60000
for s in city mono green end; do
  [ -f U_$s.exr ] || { python3 s_$s.py 3840 2400 12 /root/v3/city/tmp_U_$s.exr > /tmp/f/ulog_$s 2>&1 && mv tmp_U_$s.exr U_$s.exr; }
  MASK=1 python3 s_$s.py 1920 1200 4 /root/v3/city/tmp_M_$s.exr > /tmp/f/umlog_$s 2>&1 && mv tmp_M_$s.exr M_$s.exr; cp tmp_U_$s.json U_$s.json; python3 develop.py $s U_$s.exr /home/claude/site4/img /tmp/f/U_$s.jpg >> /tmp/f/q3.log 2>&1
  echo "$(date +%H:%M) U $s" >> /tmp/f/q3.log
done
export HAIR=30000
for s in hero tv wall city mono green end; do
  [ -f T_$s.exr ] || { PORT=.10,.90,-.55,1.95 python3 s_$s.py 1120 700 14 /root/v3/city/tmp_T_$s.exr > /tmp/f/tlog_$s 2>&1 && mv tmp_T_$s.exr T_$s.exr; }
  [ -f TM_$s.exr ] || { MASK=1 PORT=.10,.90,-.55,1.95 python3 s_$s.py 1120 700 4 /root/v3/city/tmp_TM_$s.exr > /tmp/f/tmlog_$s 2>&1 && mv tmp_TM_$s.exr TM_$s.exr; }
  python3 tall_web.py $s >> /tmp/f/q3.log 2>&1; echo "$(date +%H:%M) tall $s" >> /tmp/f/q3.log
done
