# лицарі замість воїна й темного паладина: готові моделі автора гри зі своїм скелетом, рухами й тканиною
import os,hashlib
H=os.path.dirname(os.path.abspath(__file__))
SAMP=""" {vec3 k=texture2D(tS,vU).rgb;if(vU.x>.0003)base*=k;}"""
SAMP2=""" #ifdef KNT
 vec4 k4_=texture2D(tS,vU);base=k4_.rgb;float mt_=clamp((1.-k4_.a)*1.62,0.,1.);
 #ifdef KNN
 {vec3 q1_=dFdx(vW),q2_=dFdy(vW),nx_=texture2D(tK,vU).xyz*2.-1.;vec2 s1_=dFdx(vU),s2_=dFdy(vU);vec3 a_=cross(q2_,N),b_=cross(N,q1_),T_=a_*s1_.x+b_*s2_.x,B_=a_*s1_.y+b_*s2_.y;float d_=max(dot(T_,T_),dot(B_,B_)),k_=d_==0.?0.:inversesqrt(d_);N=normalize(T_*(nx_.x*k_)-B_*(nx_.y*k_)+N*max(.2,nx_.z));}
 #endif
 #else
"""+SAMP+"""
 #endif"""
# метал: небо зверху, земля знизу, сонячний зайчик і тонкий обвід; темне світло землі гасить його так само, як решту
LIT="""
 #ifdef KNT
 {vec3 V_=normalize(cameraPosition-vW),R_=reflect(-V_,N);float nv_=max(0.,dot(N,V_)),sk_=smoothstep(.30,.95,R_.y*.5+.5),sp_=pow(max(0.,dot(R_,uSun)),mix(7.,26.,mt_))*(.25+.75*l),fr_=pow(1.-nv_,3.);vec3 en_=mix(uSh*.62,uLi*1.12,sk_);float lm_=dot(base,vec3(.3,.55,.15));
 col=mix(col,(base*1.42+lm_*.10)*en_*(.42+.58*l),mt_*.66);col+=uLi*(sp_*(mt_*.62+.035)*(base*.7+.3)+fr_*(.10+.16*mt_)*sk_*(base*.5+.25));
 col+=base*smoothstep(.46,.74,base.r-max(base.g,base.b)*1.5)*1.1;if(uKG.r>.001)col+=uKG*(pow(1.-nv_,2.2)*1.05+.05);}
 #endif"""
UN="""#ifdef KNT
uniform vec3 uKG;
#ifdef KNN
uniform sampler2D tK;
#endif
#endif
"""
def patch(w,G):
    # шейдери: повний і легкий
    G.r(SAMP,SAMP2,2)
    G.r("#if defined(ACTOR)||defined(KIT)\nuniform sampler2D tS;\n#endif\n","#if defined(ACTOR)||defined(KIT)\nuniform sampler2D tS;\n#endif\n"+UN,2)
    G.r(" #if !defined(GROUND)&&!defined(WATERP)&&!defined(LEAF)&&!defined(UPN)&&!defined(PLEAF)&&!defined(BST)&&!defined(KIT)\n float nl2="," #if !defined(GROUND)&&!defined(WATERP)&&!defined(LEAF)&&!defined(UPN)&&!defined(PLEAF)&&!defined(BST)&&!defined(KIT)&&!defined(KNT)\n float nl2=")
    G.r(" #ifdef ACTOR\n col+=vec3(.55,.75,.85)*pow(1.-max(0.,dot(N,vec3(0.,.70,.71))),2.5)*(.22+.35*uDk)*RK;"," #ifdef ACTOR"+LIT+"\n col+=vec3(.55,.75,.85)*pow(1.-max(0.,dot(N,vec3(0.,.70,.71))),2.5)*(.22+.35*uDk)*RK;")
    G.r("col=base*(mix(uSh,uLi,l)+vA*1.2);col*=1.+.16*smoothstep(.5,.8,nl)*l;col+=vec3(.55,.75,.85)","col=base*(mix(uSh,uLi,l)+vA*1.2);col*=1.+.16*smoothstep(.5,.8,nl)*l;"+LIT+"\n col+=vec3(.55,.75,.85)")
    # у фарбі лицаря колір вершин не потрібен
    G.r(" col=mix(col,vC*1.12,vG);"," #ifndef KNT\n col=mix(col,vC*1.12,vG);\n #endif",2)
    # адреси файлів із відбитком вмісту: після правки браузер не візьме старий файл зі сховку
    S=open(H+'/sys.js',encoding='utf8').read()
    for n in('lycar1.kn.gz','lycar1.nor.webp','lycar2.kn.gz','lycar2.nor.webp','./knights.js'):
        q="'"+n+"'";assert S.count(q)==1,n
        S=S.replace(q,"'"+n+"?v="+hashlib.sha256(open(H+'/assets/'+n.replace('./',''),'rb').read()).hexdigest()[:10]+"'")
    G.r("/* удар відчувається: коротка зупинка в мить влучання */",S+"/* удар відчувається: коротка зупинка в мить влучання */")
    G.r("const bladeAt=()=>{const r=hero.r;if(!r)return 0;if(cls==='warrior'&&WAOK){","const bladeAt=()=>{const r=hero.r;if(!r)return 0;if(hero.kn||cls==='warrior'&&WAOK){")
    G.r("ok=!!HERO[cls].wear;$('wdl')","ok=!!HERO[cls].wear&&!HERO[cls].kn;$('wdl')")
    G.r("if(FCI&&HERO[k].wear&&!saved.per[k])","if(FCI&&HERO[k].wear&&(HERO[k].knf||!saved.per[k]))")
    G.r("const H=HERO[k];if(!H.need21||H.dk)continue;await wLoad","const H=HERO[k];if(!H.need21||H.dk)continue;if(H.knf){try{await(await fetch(KN_.f[k].u)).arrayBuffer()}catch{}continue}await wLoad")
    G.r("self.__g={","self.__g={KN_,")
    # після переходу між землями чи зміни героя гра стартує сама: лицаря дочікуємось на екрані завантаження
    G.r("const k=self.__W.auto;self.__W.auto=null;play(k)}","const k=self.__W.auto;self.__W.auto=null;if(HERO[k]?.knf)await Promise.race([HERO[k].need21(),new Promise(r=>setTimeout(r,12000))]);play(k)}")
    G.r("faces21.webp?2'","faces21.webp?4'")
    G.r("hero.ph+=sp*dt*11.5;","if(!hero.kn)hero.ph+=sp*dt*11.5;")
    # слова під новий вигляд
    G.r("s:'Дворучний меч, лють і таран. Міцний, б’є всіх навколо.'","s:'Довгий меч, лють і таран. Міцний, б’є всіх навколо.'")
    G.r("s:'Важкий меч і демон усередині, що рветься на волю.'","s:'Важкий меч, щит із черепом і демон усередині, що рветься на волю.'")
    G.r("dark:['дворучний меч','широкий меч'","dark:['важкий меч','широкий меч'")
