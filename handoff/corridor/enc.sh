cd /root/ldr
ffmpeg -y -loglevel error -framerate 60 -i walk/%04d.jpg -vf "scale=out_color_matrix=bt709,format=yuv420p10le" -c:v libsvtav1 -preset 7 -crf 31 -svtav1-params "tune=0:lp=2:lookahead=20:keyint=200" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart t38.mp4 && mv t38.mp4 w38.mp4
ffmpeg -y -loglevel error -framerate 60 -i walk/%04d.jpg -vf "scale=2560:1600:flags=lanczos:out_color_matrix=bt709,format=yuv420p" -c:v libx264 -preset slow -crf 23 -x264-params "aq-mode=3:aq-strength=1.1:deblock=-1,-1:keyint=200:rc-lookahead=30" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart t25.mp4 && mv t25.mp4 w25.mp4
echo done > enc.done
