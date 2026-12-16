cd /root/v3/city; export FIGURE=1 KICK=2.4 HAIR=90000 BORDER=.41,.59,0,.38
for s in hero tv wall city mono green end; do
  [ -f NP_$s.exr ] || { python3 s_$s.py 6000 3750 16 /root/v3/city/tmp_NP_$s.exr > /tmp/f/plog_$s 2>&1 && mv tmp_NP_$s.exr NP_$s.exr; }
  [ -f NM_$s.exr ] || { HAIR=40000 MASK=1 python3 s_$s.py 6000 3750 4 /root/v3/city/tmp_NM_$s.exr > /tmp/f/pmlog_$s 2>&1 && mv tmp_NM_$s.exr NM_$s.exr; }
  echo "$(date +%H:%M) boy $s" >> /tmp/f/q3.log
done
