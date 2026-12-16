cd /root/v3/city; while pgrep -f "s_hero.py 2400" >/dev/null; do sleep 4; done
mkdir -p /home/claude/site4/img/m
for s in hero city mono wall tv green end; do
  [ $s = hero ] || bash go.sh $s 2160 1350 28 F
  python3 develop.py $s F_$s.exr /home/claude/site4/img /tmp/f/F_$s.jpg && echo "$(date +%H:%M) done $s" >> /tmp/f/queue.log
done
