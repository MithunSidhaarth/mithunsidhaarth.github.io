cd /root/v3/city; for s in hero mono end tv wall city green; do MASK=1 python3 s_$s.py 2160 1350 3 /root/v3/city/M_$s.exr > /tmp/f/mlog_$s 2>&1; done; echo done > /tmp/f/masks.done
