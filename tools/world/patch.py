# світ з нуля: каміння, ялини, крига, печери, море; стіни печер без смуг; піна на воді без лінійки
import os,re,hashlib
H=os.path.dirname(os.path.abspath(__file__))
def patch(w,G):
    J=open(H+'/world.js',encoding='utf8').read();hs=lambda f:hashlib.sha256(open(f'{H}/assets/{f}','rb').read()).hexdigest()[:12];h1,h2=hs(f'kit{w}.gz'),hs(f'kit{w}.webp')
    G.r("SKI=new Image(),",f"KITF=fetch('kit{w}.gz?v={h1}').then(r=>{{if(!r.ok)throw Error('kit');return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()}}).catch(()=>0),KITI=new Promise(a=>{{const i=new Image();i.onload=()=>i.decode().then(()=>a(i),()=>a(i));i.onerror=()=>a(0);i.src='kit{w}.webp?v={h2}'}}),SKI=new Image(),")
    # ---- шейдери
    assert G.ro("#ifdef ACTOR\nuniform sampler2D tS;\n#endif","#if defined(ACTOR)||defined(KIT)\nuniform sampler2D tS;\n#endif")==2
    G.r("if(!gl_FrontFacing)N=-N;\n vec3 base=vC;","if(!gl_FrontFacing)N=-N;\n vec3 base=vC;\n #ifdef KIT\n bk_=texture2D(tS,vU);base=bk_.rgb*vC;\n #endif")
    G.r("\n base=vC;\n #ifdef ACTOR","\n base=vC;\n #ifdef KIT\n bk_=texture2D(tS,vU);base=bk_.rgb*vC;\n #endif\n #ifdef ACTOR")
    G.r(" #ifdef BST\n l=max((.44+.56*smoothstep(-.6,.7,nl))*(.55+.45*sh),.40);base*=1.08;\n #endif"," #ifdef BST\n l=max((.44+.56*smoothstep(-.6,.7,nl))*(.55+.45*sh),.40);base*=1.08;\n #endif\n #ifdef KIT\n l=(.30+.70*smoothstep(-.45,.65,nl))*(.28+.72*sh);base*=1.05;\n #endif")
    G.r("&&!defined(BST)\n float nl2","&&!defined(BST)&&!defined(KIT)\n float nl2")
    assert G.ro(" #ifdef BST\n col=mix(col,bk_.rgb*1.12"," #if defined(BST)||defined(KIT)\n col=mix(col,bk_.rgb*1.12")==2
    G.r("base*=1.+(b.g-.5)*.15;l=smoothstep(-.02,.15,nl+(b.g-.5)*.26)*sh;","\n #ifdef KIT\n l=(.30+.70*smoothstep(-.45,.65,nl))*(.28+.72*sh);base*=1.05;\n #else\n base*=1.+(b.g-.5)*.15;l=smoothstep(-.02,.15,nl+(b.g-.5)*.26)*sh;\n #endif\n")
    a=" #if !defined(LEAF)&&!defined(PLEAF)\n col*=1.+.13*smoothstep(.62,.72,nl)*l;float e=min(vE.x";G.r(a,a.replace("!defined(PLEAF)","!defined(PLEAF)&&!defined(KIT)"))
    sway="\n #ifdef KW\n w.xz+=vec2(sin(uT*1.1+o.x*.7+w.y*.55),cos(uT*.9+o.z*.7+w.y*.5))*.045*max(0.,transformed.y);\n #endif"
    G.r("vec3 o=iM[3].xyz;vec4 w=iM*vec4(transformed,1.);","vec3 o=iM[3].xyz;vec4 w=iM*vec4(transformed,1.);"+sway);G.r("vec3 o=im[3].xyz;vec4 w=im*vec4(transformed,1.);","vec3 o=im[3].xyz;vec4 w=im*vec4(transformed,1.);"+sway)
    # стіни печер і круч: малюнок лягає на площину стіни, а не навскіс
    a=" vec2 bu=abs(N.y)>.62?p*.16:vec2(vW.x*.8+vW.z*.6,vW.y*1.3)*.15;\n vec4 b=texture2D(tN,bu),b2=texture2D(tN,bu*3.1+.37);"
    G.r(a," vec2 bu=p*.16;vec4 b=texture2D(tN,bu),b2=texture2D(tN,bu*3.1+.37);\n #if !defined(WATERP)&&!defined(UPN)&&!defined(FLAT)\n {float wy=smoothstep(.72,.52,abs(N.y));if(wy>.01){float kz=smoothstep(.36,.64,abs(N.z)/(abs(N.x)+abs(N.z)+.001));vec2 ua=vec2(vW.z*.21,vW.y*.072),ub=vec2(vW.x*.21,vW.y*.072)+.37;vec4 c1=mix(texture2D(tN,ua),texture2D(tN,ub),kz),c2=mix(texture2D(tN,ua*3.1+.37),texture2D(tN,ub*3.1+.37),kz);b=mix(b,c1,wy);b2=mix(b2,c2,wy);}}\n #endif")
    # ---- вода: криві живі відблиски замість рядків і світла сітка на мілині
    G.r("vec2 sp=p*vec2(.055,.30)+vec2(uT*.006,0.);float s=texture2D(tN,sp).r*.65+texture2D(tN,sp*vec2(2.1,1.7)+.4).r*.35;","vec2 wq=p+(texture2D(tN,p*.021+uT*.0016).rg-.5)*9.,sp=wq*vec2(.075,.17)+vec2(uT*.007,uT*.003);float s=texture2D(tN,sp).r*.65+texture2D(tN,sp*2.+.4).r*.35,ca=(1.-smoothstep(.012,.05,abs(texture2D(tN,wq*.085+uT*.006).r-texture2D(tN,wq*.10-uT*.005+.37).g)))*smoothstep(.40,.8,d)*smoothstep(2.6,1.1,d);")
    G.r("texture2D(tN,p*vec2(.07,.36)+vec2(uT*.006,0.)).r)","texture2D(tN,(p+(n.rg-.5)*4.)*vec2(.085,.19)+vec2(uT*.007,uT*.003)).r)")
    i=G.s.index("vec2 wq=p+");j=G.s.index("clamp(l1*.95+l2*.75+da*.7,0.,1.)",i);G.s=G.s[:j]+"clamp(l1*.95+l2*.75+da*.7+ca*.42,0.,1.)"+G.s[j+len("clamp(l1*.95+l2*.75+da*.7,0.,1.)"):]
    i=G.s.index("da=smoothstep(.80,.84,");j=G.s.index("clamp(l1*.95+l2*.75+da*.7,0.,1.)",i);G.s=G.s[:j]+"clamp(l1*.95+l2*.75+da*.7+(1.-smoothstep(.012,.06,abs(n.r-texture2D(tN,p*.083-uT*.005+.37).g)))*smoothstep(.40,.8,d)*smoothstep(2.6,1.1,d)*.40,0.,1.)"+G.s[j+len("clamp(l1*.95+l2*.75+da*.7,0.,1.)"):]
    # ---- скелі: замість рівних смуг по висоті — тріщини й мазки згори вниз
    n_=G.ro("rk*=mix(.72,1.16,smoothstep(.08,.20,bd)*smoothstep(1.,.84,bd))*(.80+.42*step(.5,b.g));","rk*=mix(.90,1.08,smoothstep(.08,.20,bd)*smoothstep(1.,.84,bd))*mix(.74,1.16,smoothstep(.34,.64,b.r*.7+b2.g*.3))*(.93+.14*step(.5,b.g));")
    m_=G.ro("*mix(.70,1.12,smoothstep(.08,.20,bd)*smoothstep(1.,.84,bd));","*mix(.90,1.06,smoothstep(.08,.20,bd)*smoothstep(1.,.84,bd))*mix(.74,1.16,smoothstep(.34,.64,b.r*.7+b2.g*.3));")
    print('   земля',w,'скелі:',n_,m_)
    # ---- підлога печер: холодні тіні, тепле світло, мох і мідна зелень
    if w==2:
        G.r("vec3 lo=byZone(z,vec3(.25,.21,.21),vec3(.29,.195,.15),","vec3 lo=byZone(z,vec3(.235,.205,.265),vec3(.285,.185,.195),")
        G.r("vec3 mi=byZone(z,vec3(.34,.29,.275),vec3(.39,.265,.19),","vec3 mi=byZone(z,vec3(.365,.305,.305),vec3(.44,.285,.215),")
        G.r("vec3 hi=byZone(z,vec3(.44,.375,.33),vec3(.51,.355,.25),","vec3 hi=byZone(z,vec3(.52,.435,.365),vec3(.62,.43,.29),")
        G.r(" return mix(mix(lo,mi,m),hi,h)*(1.+(b-.5)*.09);}"," vec3 gR=mix(mix(lo,mi,m),hi,h);float gm=smoothstep(.535,.60,TX(tN,p*.030+.71).r*.68+TX(tN,p*vec2(.12,.16)+.2).g*.32)*(1.-min(1.,rg.x+rg.y+rg.z));vec3 gc=byZone(z,vec3(.215,.385,.335),vec3(.235,.405,.385),vec3(.13,.43,.45),vec3(.72,.86,.96),vec3(.80,.655,.40));gR=mix(gR,gc*mix(.80,1.10,smoothstep(.44,.56,b)),gm*.82);\n return gR*(1.+(b-.5)*.09);}")
    if w==1:
        G.r("vec3 lo=byZone(z,vec3(.44,.62,.30),vec3(.55,.37,.26),","vec3 lo=byZone(z,vec3(.44,.62,.30),vec3(.50,.335,.31),")
        G.r("vec3 mi=byZone(z,vec3(.60,.74,.34),vec3(.71,.50,.34),","vec3 mi=byZone(z,vec3(.60,.74,.34),vec3(.72,.495,.345),")
        G.r("vec3 hi=byZone(z,vec3(.80,.83,.43),vec3(.84,.63,.42),","vec3 hi=byZone(z,vec3(.80,.83,.43),vec3(.89,.685,.44),")
        G.r(" return mix(mix(lo,mi,m),hi,h)*(1.+(b-.5)*.09);}"," vec3 gR=mix(mix(lo,mi,m),hi,h);float gm=smoothstep(.53,.60,TX(tN,p*.030+.71).r*.68+TX(tN,p*vec2(.12,.16)+.2).g*.32)*(1.-min(1.,rg.x+rg.y+rg.z))*z.x*(1.-z.y)*(1.-z.z)*(1.-z.w);gR=mix(gR,mix(vec3(.50,.50,.31),vec3(.66,.63,.38),smoothstep(.44,.56,b)),gm*.80);\n return gR*(1.+(b-.5)*.09);}")
    # ---- білий колір не вигорає: світле стискається м'яко, малюнок на снігу й камені видно
    n_=G.ro("gl_FragColor=vec4(col,al);","\n #ifndef BAKE\n col=min(col,.83+(col-.83)*.48);\n #endif\n gl_FragColor=vec4(col,al);");assert n_==2,n_
    # ---- де тепер стоять речі
    G.r("const CHK=phone&&WLD<3?17:26,chunks={};",J+"const CHK=phone&&WLD<3?17:26,chunks={};")
    G.r("=>{const m=mkInst(geo,M.prop,","=>{const kq=WK.on&&WK.k['n_'+n]?'n_'+n:0,m=mkInst(kq?WK.g(kq):geo,kq?WK.M:M.prop,")
    if w<3:
        G.r("return M[k]||(M[k]={c:new Col(),l:new Leaves()})};","if(M[k])return M[k];const o=M[k]={c:new Col(),l:new Leaves()};o.c.wk=M===chunks;return o};")
        G.r("V(a[3],a[3],a[3]));o.setMatrixAt(i,M4);if(a[5])","Array.isArray(a[3])?V(...a[3]):V(a[3],a[3],a[3]));o.setMatrixAt(i,M4);if(a[5])")
        G.r("function conifer(x,z,s,t){if(open(x,z))return;const{c}=chunk(x,z),y=","function conifer(x,z,s,t){if(open(x,z))return;const{c:c0}=chunk(x,z),c=wkSub(c0,'fr'+t,x,height(x,z)-.12,z,s*1.02,x*3+z),y=")
        kind={0:"(zoneW(x,z)[2]>.35?'bS':'bM')",1:"(r=>r===1?'bO':r===3?'bS':r===0||r>5?'bD':'bM')(landAt0(x,z))",2:"(r=>r===4?'bD':r===3?'bI':r===2?'bG':'bC')(landAt0(x,z))"}[w]
        G.r("function rock(c,x,y,z,r,co=pick(STONE),sq=.7){",f"function rock(c,x,y,z,r,co=pick(STONE),sq=.7){{if(WK.on&&c.wk&&r>=.28){{const p=V(x,y,z).applyMatrix4(c.st.at(-1)),q=((x,z)=>{kind})(p.x,p.z)+wkH(x,z,3);if(WK.k[q]){{rock0_(wkSub(c,q,x,y-r*.42,z,r*1.02,x*3+z),x,y,z,r,co,sq);return}}}}")
        G.r("const stump=(c,x,y,z,r,h,co=BK)=>{","const stump=(c,x,y,z,r,h,co=BK)=>{if(WK.on&&c.wk&&WK.k.stump){stump0_(wkSub(c,'stump',x,y-.02,z,[r/.44,h/.66,r/.44],x*3+z),x,y,z,r,h,co);return}") if w!=2 else None
        G.r("const logT=(c,a,b,r,co=BK,hol=0)=>{","const logT=(c,a,b,r,co=BK,hol=0)=>{if(WK.on&&c.wk&&WK.k.logM&&!hol){const L=hypot(b[0]-a[0],b[1]-a[1],b[2]-a[2]);if(L>1.2&&abs(b[1]-a[1])<L*.16){logT0_(wkSub(c,'logM',(a[0]+b[0])/2,(a[1]+b[1])/2-r*.95,(a[2]+b[2])/2,[L/3.7,r/.33,r/.33],Math.atan2(-(b[2]-a[2]),b[0]-a[0])),a,b,r,co,hol);return}}")
        if w:
            G.r("const stoneK=(c,x,y,z,r,t)=>{","const stoneK=(c,x,y,z,r,t)=>{if(WK.on&&c.wk&&r>=.28){const q="+("(t===1?'bO':t===3?'bS':t===0||t>5?'bD':'bM')" if w==1 else "(t===4||t===7?'bD':t===3?'bI':t===2?'bG':'bC')")+"+wkH(x,z,3);stoneK0(wkSub(c,q,x,y-.12,z,r*1.02,x*3+z),x,y,z,r,t);return}stoneK0(c,x,y,z,r,t)};const stoneK0=(c,x,y,z,r,t)=>{")
            G.r("for(const k in INST){const[,n,i]=","for(const k in INST){if(WK.on&&WK.k[k]){WKL[k]=(WKL[k]||[]).concat(INST[k]);continue}const[,n,i]=")
        if w==2:
            G.r("else c.add(ICO(1,1),pick(l===7?BAS:l===2?MOSS:OCH),{","else wkSub(c,(l===2?'bG':'bC')+wkH(x,z,3),x,height(x,z)-.12,z,.55+.5*(((x*7.7+z*3.1)%1+1)%1),x+z).add(ICO(1,1),pick(l===7?BAS:l===2?MOSS:OCH),{")
        G.r('function draw(){if(dlOn){dlDraw();return}','function draw(){if(dlOn){dlDraw();return}wkStep(look.x,look.z);')
        # гриби
        G.r("const mush=(c,x,y,z,s,co='#c4483a',gl=0,st='#efe2c8')=>{","const mush=(c,x,y,z,s,co='#c4483a',gl=0,st='#efe2c8')=>{if(WK.on&&c.wk&&s>=.22){mush0_(wkSub(c,wkMush(co),x,y-.04*s,z,s*1.06,x*5+z),x,y,z,s,co,gl,st);return}mush0_(c,x,y,z,s,co,gl,st)};const mush0_=(c,x,y,z,s,co='#c4483a',gl=0,st='#efe2c8')=>{")
        if w==2:G.r("X=0,Z=12,glo=c=>{for(const[x,z,h,r]of[[0,0,1.1,.5],[.6,.25,.7,.34],[-.5,.3,.55,.28]]){","X=0,Z=12,glo=c=>{for(const[x,z,h,r]of[[0,0,1.1,.5],[.6,.25,.7,.34],[-.5,.3,.55,.28]]){if(WK.on&&c.wk){wkAt(c,'msC',x,-.05,z,h*1.02,x*9);if(h>1)wkAt(c,'spo1',-.1,0,.55,.8,2);continue}")
        # голі місця
        zn={0:"(x,z)=>{const g=rgn(x,z);if(g)return g===6?2:g===7?5:0;const w=zoneW(x,z);return w[3]>.5?4:w[2]>.5?3:w[1]>.5?2:w[0]>.5?1:0}",1:"landAt0",2:"landAt0"}[w]
        ZM={0:"{t:['tuG','tuA','tuD','tuW','tuN',''],f:['flW','flB','hoD','','flN',''],h:['flR','tuA','tuD','','hoN','']}",
            1:"{t:['tuG','dry0','tuD','tuW','tuG','','dry0','dry1','tuG'],f:['flR','dry1','hoJ','','flW','','dry1','dry0','orc'],h:['agv','pebO','orc','','flR','','','pebO','hoJ']}",
            2:"{t:['spo1','','spo0','','','pebC','','pebC'],f:['msC','cryO1','spo1','pebC','pebC','','','cryO1'],h:['pebC','pebC','msV','','','spo1','','']}"}[w]
        F={0:"""[['bM0',[0,1,2,4],44,1.9,.6,1.15,.9,[['@t',4,.1,1.1],['@f',2,.2,1.5],['peb',1,.1,1,.7,1.2]]],['bM1',[0,1,2,4],46,1.3,.35,.65,.8,[['@t',3,.1,.9],['@h',1,.2,1.2]]],
             ['bS0',[3],22,1.9,.6,1.1,.9,[['@t',3,.1,1.2],['peb',2,.1,1.2,.7,1.2]]],['bS1',[3],22,1.3,.35,.65,.8,[['@t',2,.1,1]]],
             ['logM',[0,2,4],20,2.4,.9,1.2,1.2,[['mus',1,.1,.6,.8,1.2],['@t',4,0,1.2],['@f',2,.2,1.4]]],['stump',[0,1,2],22,1.7,.9,1.3,.7,[['mus',1,.1,.5,.7,1.1],['@t',3,.1,1],['@f',1,.2,1]]],
             ['ru',[4,5],9,2.3,.9,1.2,.9,[['peb',3,.1,1.4,.8,1.5],['@t',3,.2,1.6]]],
             ['',[0,1,2,4],PH?520:900,.8,1,1,0,[['@t',5,0,2],['@f',3,0,1.5],['@h',1,.3,1.8]]],['',[3],PH?90:170,.8,1,1,0,[['@t',4,0,1.7]]],
             ['peb',null,150,.5,.7,1.5,0],['mus',[0,2,4],60,.7,.7,1.3,0]]""",
           1:"""[['rkO2',[1],18,3.2,.8,1.25,1.6,[['pebO',4,.2,1.8,.8,1.7],['dry1',3,.2,1.6]]],['hoo',[1],24,2.5,.9,1.6,1.0,[['pebO',3,.1,1.5,.8,1.6],['dry0',3,.2,1.5]]],['spiO',[1],12,2.8,.7,1.0,1.1,[['pebO',3,.2,1.6,.9,1.8],['dry1',2,.2,1.5]]],
             ['bO0',[1],46,1.9,.7,1.4,.9,[['pebO',2,.1,1.3,.7,1.4],['@t',3,.1,1.3]]],['bO1',[1],60,1.3,.4,.75,.8,[['pebO',2,.1,1,.6,1.2],['@f',2,.1,1.1]]],['cact0',[1,7],22,1.5,.8,1.25,.5,[['dry0',2,.2,1.2],['pebO',1,.2,1,.7,1.2]]],['cact2',[1,7],36,1.1,.8,1.3,.5,[['dry1',2,.2,1.1]]],
             ['bon',[1,7],14,2.8,.9,1.3,1.3,[['dry0',3,.1,1.4],['pebO',2,.2,1.5,.7,1.3]]],['bM0',[2,4,0],46,1.9,.6,1.15,.9,[['@t',4,.1,1.2],['@f',2,.2,1.5]]],['bM1',[2,4,0],44,1.3,.35,.65,.8,[['@t',3,.1,1],['@h',1,.2,1.2]]],['bS0',[3],20,1.9,.6,1.1,.9,[['@t',3,.1,1.2]]],['bS1',[3],20,1.3,.35,.65,.8,[['@t',2,.1,1]]],
             ['logM',[2,4],18,2.4,.9,1.2,1.2,[['mus',1,.1,.6,.8,1.2],['@t',4,0,1.2],['@f',2,.2,1.4]]],['stump',[2,4],16,1.7,.9,1.3,.7,[['mus',1,.1,.5,.7,1.1],['@t',3,.1,1]]],['ru',[7,6],12,2.3,.9,1.3,.9,[['pebO',3,.1,1.4,.8,1.5],['@t',3,.2,1.6]]],
             ['',[1,6,7],PH?260:460,.8,1,1,0,[['@t',4,0,1.9],['@f',3,0,1.7],['@h',1,.2,1.8]]],['',[0,2,4,8],PH?420:760,.8,1,1,0,[['@t',5,0,2],['@f',3,0,1.5],['@h',1,.3,1.8]]],['',[3],PH?70:130,.8,1,1,0,[['@t',4,0,1.7]]],
             ['pebO',[1],200,.5,.8,1.9,0],['peb',[0,2,3,4],120,.5,.7,1.5,0],['mus',[2,4],40,.7,.7,1.3,0],['agv',[0,8],50,.9,.7,1.1,0]]""",
           2:"""[['stag2',[0,1,2,5,7],70,1.2,.6,1.2,.45,[['pebC',2,.1,1,.7,1.3],['@t',2,.1,1]]],['bC0',[0,1,5,7],36,1.9,.6,1.15,.9,[['pebC',3,.1,1.3,.7,1.5],['@f',1,.1,1.1,.5,.9]]],['bC1',[0,1,5,7],46,1.3,.35,.65,.8,[['pebC',2,.1,1,.6,1.2]]],['cryO0',[1,5,7],26,1.1,.5,1.0,.5,[['cryO1',2,.1,.9,.3,.7],['pebC',2,.1,1,.7,1.2]]],['cryV0',[0,1,7],18,1.1,.35,.75,.4,[['pebC',1,.1,.8,.7,1.2]]],
             ['bon',[1,4],12,2.8,.8,1.2,1.3,[['pebC',3,.1,1.4,.7,1.3]]],['cryT',[2],34,1.0,.5,1.1,.4,[['spo1',2,.1,.9,.7,1.3]]],['bG0',[2],28,1.9,.6,1.1,.9,[['spo0',2,.1,1.1,.7,1.3],['spo1',2,.1,1.3,.7,1.3]]],['cryI2',[3],50,1.0,.6,1.3,.4,[['pebC',1,.1,1,.7,1.2]]],['bI0',[3],24,1.9,.6,1.1,.9,[['pebC',2,.1,1.2,.8,1.4]]],['bI1',[3],26,1.3,.35,.65,.8],['bD0',[4],26,1.9,.6,1.1,.9,[['pebC',2,.1,1.2,.8,1.4]]],['bD1',[4],32,1.3,.35,.65,.8],['logM',[2],8,2.4,.9,1.2,1.2,[['msC',2,.1,.7,.5,.9],['spo0',2,.1,1.1,.7,1.2]]],
             ['',[0],PH?90:150,.8,1,1,0,[['spo1',2,0,1.2,.7,1.3],['msC',1,0,.8,.45,.8],['pebC',2,0,1.6,.7,1.4]]],['',[2],PH?140:260,.8,1,1,0,[['spo0',3,0,1.5,.7,1.5],['spo1',3,0,1.7,.7,1.5],['msV',1,0,1,.5,.9]]],['pebC',null,260,.5,.8,1.9,0]]"""}[w].replace('PH?','phone?')
        G.before("{const cu=[];","if(WK.on){wkFill("+zn+",free,pathD,"+ZM+","+F+",[...beacons,...sparks,...chests,...folk,...Object.values(NODES).flatMap(n=>n.L),...[SCARE,RUNE,CAND,CAVE.levers,typeof CCH==='undefined'?[]:CCH].flat(),...Object.values(PLACE).map(p=>({x:p[0],z:p[1]}))]);wkFlush()}\n")
    else:
        G.r("const KG={},GI3={},kDef=(k,mk)=>KG[k]=mk;","const KG={},GI3={},kDef=(k,mk)=>KG[k]=WK.on&&WK.k[k]?n=>{const m=mkIn_(WK.g(k),/^kl/.test(k)?WK.Mw:WK.M,n);m.castShadow=m.receiveShadow=true;return m}:mk;")
