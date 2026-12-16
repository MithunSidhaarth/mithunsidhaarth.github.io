cd /root/v3/city
for s in tv wall city mono green end; do while [ ! -f NM_$s.exr ]; do sleep 3; done; sleep 1; nice -n -2 python3 person_web.py $s >> /tmp/f/q3.log 2>&1; echo "$(date +%H:%M) web $s" >> /tmp/f/q3.log; done
