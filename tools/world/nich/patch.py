# ніч ліхтарів: довша й темніша ніч, кола теплого світла від ліхтарів, вікон і ліхтариків перехожих, світляки, цвіркуни
import os,re
H=os.path.dirname(os.path.abspath(__file__))
def patch(w,G):
    G.r("const K=[[0,[1,1,1],[1,1,1],0],[.52,[1,1,1],[1,1,1],0],[.63,[1.10,.94,.76],[1,.92,1],.02],[.71,[.98,.78,.78],[.84,.78,1.02],.16],[.78,[.66,.74,.98],[.64,.70,1.0],.30],[.89,[.64,.73,1.0],[.62,.69,1.0],.30],[.95,[1.02,.88,.86],[.90,.86,1.04],.10],[1,[1,1,1],[1,1,1],0]];",
        "const K=[[0,[1,1,1],[1,1,1],0],[.47,[1,1,1],[1,1,1],0],[.56,[1.12,.93,.72],[1,.90,1],.02],[.63,[1.0,.72,.70],[.80,.70,1.0],.15],[.70,[.40,.50,.90],[.39,.45,.90],.35],[.90,[.38,.49,.91],[.37,.44,.90],.35],[.96,[1.02,.86,.82],[.88,.82,1.04],.08],[1,[1,1,1],[1,1,1],0]];")
    G.r("set(o){if(o.day!=null)day=o.day;","nite:()=>!WL.on&&!CIN&&(WLD===2||P.x<CX0)?.42:out()||CIN||(MOODS[max(0,P.land)]?.dk||0)>.33?0:clamp((tod(day)[2]-.02)/.30),\n  set(o){if(o.day!=null)day=o.day;")
    G.r("function fxStep(dt){",open(H+'/sys.js').read()+"function fxStep(dt){");G.r("LIFE_.step(dt);GLADE_.step(dt);","LIFE_.step(dt);NICH_.step(dt);GLADE_.step(dt);")
    G.r("if(w.lm)w.lm.visible=nite||WLD===2;","if(w.lm){w.lm.visible=nite||WLD===2;if(w.lm.visible)NICH_.walker(w.x,ground(w.x,w.z),w.z)}")
    G.r("nt=l===2||l===4;let fire=0;","nt=l===2||l===4||NICH_.n>.5&&l!==3&&l!==7&&!cave;let fire=0;")
    G.r("vi?'village':l===2||l===4?'night'","vi?'village':l===2||l===4||NICH_.n>.6&&l!==3?'night'")
    # світляки вночі
    m=re.search(r"fly=([^,;]{3,40}),(bub=la>5,)?c=(\(sprV&&la<3\?\[1,\.80,\.90\]:AC\[la\]\)|AC\[la\]),A=air\.geometry\.attributes;",G.s);assert m,w
    cold={0:'la!==3&&la!==7',1:'la!==3&&la!==7',2:'false',3:'(la===4||la===5||sprV&&la<3)',4:'la<6'}[w]
    G.r(m.group(0),f"nf_=NICH_.n>.45&&{cold},fly=({m.group(1)})||nf_,{m.group(2) or ''}c=nf_?[1,.84,.40]:{m.group(3)},A=air.geometry.attributes;")
    G.r("v=la===0?i%4===0:la===1?i%2===0:1;A.position.setXYZ(i,X,","v=la===0?i%(nf_?2:4)===0:la===1?i%2===0:1;A.position.setXYZ(i,X,")
    G.r("self.__g={","self.__g={NICH_,")
