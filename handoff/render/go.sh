cd /root/v3/city; python3 s_$1.py $2 $3 $4 /root/v3/city/$5_$1.exr > /tmp/f/log_$1 2>&1; grep -E "Error|line [0-9]+, in <mod|polys" /tmp/f/log_$1 | tail -4
