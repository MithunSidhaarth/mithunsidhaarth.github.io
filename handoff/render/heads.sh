cd /root/v3/city; export FIGURE=1 KICK=2.4
for s in hero city wall mono tv green end; do
  [ -f heads/$s.ok ] || { HAIR=90000 HEADS=25 nice -n 4 python3 s_$s.py 6000 3750 22 /root/v3/city/heads/$s.exr > /tmp/f/heads_$s.log 2>&1 && grep -q "^masks" /tmp/f/heads_$s.log && cp /root/boy/heads.json heads/$s.json && touch heads/$s.ok; }
  echo "$(date +%H:%M) heads $s" >> /tmp/f/q3.log
done
export BORDER=.41,.59,0,.38 NOBOY=1 HAIR=2000
[ -f NP_gone.exr ] || python3 s_end.py 6000 3750 16 /root/v3/city/tmp_NP_gone.exr > /tmp/f/gone.log 2>&1 && mv tmp_NP_gone.exr NP_gone.exr
[ -f NM_gone.exr ] || MASK=1 python3 s_end.py 6000 3750 4 /root/v3/city/tmp_NM_gone.exr > /tmp/f/gonem.log 2>&1 && mv tmp_NM_gone.exr NM_gone.exr
echo "$(date +%H:%M) gone" >> /tmp/f/q3.log
# added while running: bash reads the script as it goes
