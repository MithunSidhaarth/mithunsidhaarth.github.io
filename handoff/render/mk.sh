python3 figtest.py 2>&1 | grep -E "Error|line"; python3 -c "
import cv2,numpy as np
cv2.imwrite('/tmp/f/fig$1.png',np.hstack([cv2.imread(f'/tmp/f/fig{i}.png')[40:,:,:3] for i in range(4)]))"
