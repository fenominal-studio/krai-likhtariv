# дивовижі: велетенські ліплені місця; знайти всі в землі — скриня
import os,hashlib,json,glob
H=os.path.dirname(os.path.abspath(__file__))
def patch(w,G):
    hs=lambda f:hashlib.sha256(open(f,'rb').read()).hexdigest()[:10]
    HH={os.path.basename(f)[3:].rsplit('.',1)[0]:hs(f) for f in sorted(glob.glob(H+'/assets/dv_*'))}
    need=set()
    data=open(H+'/data.js',encoding='utf8').read()
    D=data+"const DVH="+json.dumps(HH,separators=(',',':'))+";\n"
    a="/* ============ ЖИВІ МОДЕЛІ: набір «Атлас долини» автора гри, скелети й власні анімації ============ */"
    if w<3:G.before(a,D)
    else:G.before(a,D+"""{const ok=(x,z,r)=>{if(abs(x)>490||abs(z)>490||pathD(x,z)<r*.8+.6||waterSd(x,z)<r*.7+.8||FTS.some(f=>hypot(f.x-x,f.z-z)<f.r+r+1.5)||!rch(x,z))return 0;for(let i=0;i<8;i++)if(steep(x+cos(i*.785)*r*.8,z+sin(i*.785)*r*.8)||pathD(x+cos(i*.785)*r,z+sin(i*.785)*r)<.5)return 0;if(CAMPS.some(c=>hypot(c.x-x,c.z-z)<(c.r||6)+r+3)||HOMES.some(q=>hypot(q[0]-x,q[1]-z)<r+9)||KEEP.some(q=>hypot(q[0]-x,q[1]-z)<q[2]+r)||VIEWS.some(q=>hypot(q[0]-x,q[1]-z)<20)||BRG.some(b=>hypot(b[0]-x,b[1]-z)<b[2]+r+3))return 0;return!near_(x,z,r).some(s=>hypot(x-s[0],z-s[1])<s[2]+r)};
 dvPlace(ok,(x,z)=>landAt0(x,z));for(const d of DVS){ftAdd({x:d.x,z:d.z,r:d.R+1.6,f:()=>{for(const[x,z,r]of d.b)block(x,z,r)}});ftAdd({x:d.x,z:d.z+d.R+2.2,r:d.R+.6,f:()=>{}})}}
""")
    G.before("const GLADE_=(()=>{",open(H+'/sys.js',encoding='utf8').read())
    G.r("bossOn?3:0,min(1,dt*2.4)","bossOn?3:DIVO_.cam(),min(1,dt*2.4)")
    G.r("GLADE_.step(dt);","GLADE_.step(dt);DIVO_.step(dt);");G.r("self.__g={","self.__g={DIVO_,");G.r("GLADE_.map(lab,dot);","GLADE_.map(lab,dot);DIVO_.map(lab,dot);")
    if w<3:
        G.before("if(WK.on){wkFill(","dvPlace((x,z,r)=>free(x,z,r)&&pathD(x,z)>r*.8+.5&&hypot(x-CITY[0],z-CITY[1])>27&&!HOMES.some(h=>hypot(h[0]-x,h[1]-z)<r+9.5),landAt,[...beacons,...sparks,...chests,...folk,...Object.values(NODES).flatMap(n=>n.L),...SPAWN.map(s=>({x:s.p[0],z:s.p[1]})),...[SCARE,RUNE,CAND,CAVE.levers,typeof CCH==='undefined'?[]:CCH].flat(),...Object.values(PLACE).map(p=>({x:p[0],z:p[1]}))]);for(const d of DVS)for(const[x,z,r]of d.b)block(x,z,r);dvClear();\n")
