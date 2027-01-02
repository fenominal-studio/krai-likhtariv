#!/usr/bin/env python3
"""Вставити tools/knights/sys.js у всі game*.js разом із відбитками файлів лицарів.
Запускати після зміни sys.js, knights.js або lycar*.kn.gz; далі — tools/refresh_boot_assets.py."""
from pathlib import Path
import hashlib
R=Path(__file__).resolve().parents[2];A='const KN_={';Z="p.need21=async()=>{if(await KN_.load(k))return;return n0?.call(p)}}"
S=(R/'tools/knights/sys.js').read_text(encoding='utf8');S=S[S.index(A):S.index(Z)+len(Z)]
for n in('lycar1.kn.gz','lycar1.nor.webp','lycar2.kn.gz','lycar2.nor.webp','./knights.js'):
    q="'"+n+"'";assert S.count(q)==1,n
    S=S.replace(q,"'"+n+'?v='+hashlib.sha256((R/n).read_bytes()).hexdigest()[:10]+"'")
for w in range(5):
    p=R/f'game{w}.js';s=p.read_text(encoding='utf8');a=s.index(A);b=s.index(Z,a)+len(Z);p.write_text(s[:a]+S+s[b:],encoding='utf8')
print('Лицарів вставлено в п\'ять земель')
