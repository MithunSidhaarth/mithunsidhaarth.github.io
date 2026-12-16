cd /root/v3/city; export FIGURE=1 KICK=4 BORDER=.44,.56,0,.31
for s in hero city mono wall tv green end; do
  python3 s_$s.py 7680 4800 18 /root/v3/city/P_$s.exr > /tmp/f/plog_$s 2>&1
  MASK=1 python3 s_$s.py 7680 4800 4 /root/v3/city/PM_$s.exr > /tmp/f/pmlog_$s 2>&1
  echo "$(date +%H:%M) person $s" >> /tmp/f/q3.log
done
for p in $(pgrep -f "s_green.py 3840|bash q6.sh"); do kill -CONT $p; done
