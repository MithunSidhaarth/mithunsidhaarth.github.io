cd /root/v3/city; export HAIR=30000
for s in mono green end; do
  [ -f T_$s.exr ] || { PORT=.10,.90,-.55,1.95 python3 s_$s.py 1120 700 14 /root/v3/city/tmp_T_$s.exr > /tmp/f/tlog_$s 2>&1 && mv tmp_T_$s.exr T_$s.exr; }
  [ -f TM_$s.exr ] || { MASK=1 PORT=.10,.90,-.55,1.95 python3 s_$s.py 1120 700 4 /root/v3/city/tmp_TM_$s.exr > /tmp/f/tmlog_$s 2>&1 && mv tmp_TM_$s.exr TM_$s.exr; }
  python3 tall_web.py $s >> /tmp/f/q3.log 2>&1; echo "$(date +%H:%M) tall $s" >> /tmp/f/q3.log
done
