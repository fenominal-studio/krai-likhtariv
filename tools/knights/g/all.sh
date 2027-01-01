# після зміни сітки: барви вершин, тканина, атлас, фарба, файл
set -e
cd /home/claude/dk
n=$1
python3 - <<P
import sys;sys.path.insert(0,'/home/claude/dk')
import numpy as np,wl
d=np.load('g/$n'+'_low.npz');np.save('g/$n'+'_vc.npy',wl.vcolor('$n',d['V']))
P
python3 g/cl_$n.py | tail -2
python3 g/atlas.py $n 2048 | tail -3
