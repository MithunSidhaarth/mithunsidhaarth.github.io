while pgrep -f heads.sh >/dev/null; do sleep 4; done
cd /root/v3/city; export FIGURE=1 KICK=2.4 NOBOY=1 HAIR=2000 PORT=.10,.90,-.55,1.95
[ -f T_gone.exr ] || { python3 s_end.py 1120 700 14 /root/v3/city/tmp_T_gone.exr > /tmp/f/tgone.log 2>&1 && mv tmp_T_gone.exr T_gone.exr; }
[ -f TM_gone.exr ] || { MASK=1 python3 s_end.py 1120 700 4 /root/v3/city/tmp_TM_gone.exr > /tmp/f/tmgone.log 2>&1 && mv tmp_TM_gone.exr TM_gone.exr; }
echo "$(date +%H:%M) tallgone" >> /tmp/f/q3.log
