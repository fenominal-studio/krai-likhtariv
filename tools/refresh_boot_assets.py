#!/usr/bin/env python3
"""Refresh content-hashed startup asset URLs after a model/texture or code update.
Invoke from any directory before publishing. Raw assets are never rewritten.
"""
from pathlib import Path
import hashlib,re
ROOT=Path(__file__).resolve().parent.parent
def stamp(name):return hashlib.sha256((ROOT/name).read_bytes()).hexdigest()[:12]
core=['rigs.txt','pack.json','skins.webp','./enemy-motion.js']
for w in range(5):
 p=ROOT/f'game{w}.js';s=p.read_text()
 for name in core+[f'beasts{w}.gz',f'beasts{w}.webp']:
  # Only exact literal URLs, not comments, paths, or other models. Preserve query shape for the native retry controller.
  rx=r"(['\"])"+re.escape(name)+r"(?:\?[^'\"]*)?\1"
  new=f"{name}?v={stamp(name)}"
  s,num=re.subn(rx,lambda m:m[1]+new+m[1],s)
  if not num:raise SystemExit(f'Missing bootstrap reference {name} in {p.name}')
 p.write_text(s)
# Hash the five world scripts; shared world resources keep their own independent content hash.
digest=hashlib.sha256()
for w in range(5):digest.update((ROOT/f'game{w}.js').read_bytes())
p=ROOT/'index.html';s=p.read_text();s,n=re.subn(r"(fetch\('game'\+w\+'\.js\?v=)[^']+(')",lambda m:m[1]+digest.hexdigest()[:12]+m[2],s)
if n!=1:raise SystemExit('Expected exactly one world loader')
# Shared manager UI assets have their own hashes, independent of world modules.
for name in ('manager-mobile.css','manager-touch.js','story-dungeons.js','world-events.css','world-events.js','arcade-minigames.css','arcade-minigames.js'):
 if (ROOT/name).is_file():
  s,num=re.subn(r'("'+re.escape(name)+r'\?v=)[^"]+(")',lambda m:m[1]+stamp(name)+m[2],s)
  if num!=1:raise SystemExit(f'Expected one startup reference for {name}')
p.write_text(s)
print('Updated five world loaders and shared startup resources',digest.hexdigest()[:12])
