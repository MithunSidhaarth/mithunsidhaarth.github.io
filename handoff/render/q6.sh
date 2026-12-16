cd /root/v3/city; D=/home/claude/site4/img
dev(){ python3 develop.py $1 $2_$1.exr $D /tmp/f/$2_$1.jpg && echo "$(date +%H:%M) done $2 $1" >> /tmp/f/q3.log; }
for s in wall green end; do bash go.sh $s 2160 1350 12 H; dev $s H; done
BORDER=0,.5 python3 s_wall.py 3840 2400 12 /root/v3/city/U_wall_L.exr > /tmp/f/log_wL 2>&1
BORDER=.5,1 python3 s_wall.py 3840 2400 12 /root/v3/city/U_wall_R.exr > /tmp/f/log_wR 2>&1
cp U_wall_L.json U_wall.json; mkdir -p /tmp/f/wimg/m; dev wall U
for s in green end city mono; do
  bash go.sh $s 3840 2400 12 U
  [ $s = city ] && MASK=1 python3 s_city.py 1920 1200 3 /root/v3/city/M_city.exr > /tmp/f/mlog_city 2>&1
  dev $s U
done
