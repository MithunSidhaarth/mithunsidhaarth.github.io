cd /root/v3/city
for s in wall tv green end city mono; do
  bash go.sh $s 3840 2400 12 U
  [ $s = city ] && MASK=1 python3 s_city.py 1920 1200 3 /root/v3/city/M_city.exr > /tmp/f/mlog_city 2>&1
  python3 develop.py $s U_$s.exr /home/claude/site4/img /tmp/f/U_$s.jpg && echo "$(date +%H:%M) done $s" >> /tmp/f/q3.log
done
