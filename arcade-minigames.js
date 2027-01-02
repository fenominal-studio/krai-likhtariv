/* Original, dependency-free lightweight puzzle library. No save or reward ownership. */
(() => {
'use strict';
const DOC=document, types=[['leaf','❧','Листок'],['spark','✦','Іскра'],['water','◆','Кристал'],['sun','☀','Сонце'],['moon','☾','Місяць']];
let active=null;
const el=(tag,cls,text)=>{let e=DOC.createElement(tag);if(cls)e.className=cls;if(text!==undefined)e.textContent=text;return e};
const btn=(text,fn,cls='')=>{let b=el('button','kla-btn '+cls,text);b.type='button';b.onclick=fn;return b};
const N=5;
function matches(g){
  let groups=[];
  for(let axis=0;axis<2;axis++)for(let line=0;line<N;line++){
    let i=0;const at=n=>axis===0?line*N+n:n*N+line;
    while(i<N){let j=i+1;while(j<N&&g[at(i)]===g[at(j)])j++;
      if(j-i>=3)groups.push(Array.from({length:j-i},(_,n)=>at(i+n)));i=j;}
  }
  return groups;
}
function adj(a,b){return Math.abs((a%N)-(b%N))+Math.abs(Math.floor(a/N)-Math.floor(b/N))===1}
function swap(g,a,b){[g[a],g[b]]=[g[b],g[a]]}
function possibilities(g){
  let r=[];
  for(let a=0;a<g.length;a++)for(let b=a+1;b<g.length;b++){
    if(!adj(a,b)||g[a]===g[b])continue;
    swap(g,a,b);let found=matches(g);if(found.length)r.push({a,b,groups:found,colors:found.map(m=>g[m[0]])});swap(g,a,b);
  }
  return r;
}
function makeMatch(ctx){
  const board=el('div','kla-match-board'), control=el('div','kla-controls'), goalCount=ctx.tier;
  ctx.body.append(board,control);
  const description=el('p','kla-instruction','Поміняй місцями сусідні знаки, щоб утворився ряд із трьох однакових.');
  let score=el('div','kla-goals'), note=el('p','kla-note',''), hint=btn('Підказка',showHint), restart=btn('Заново',reset);
  control.append(description,score,note,el('div','kla-spacer'),hint,restart);
  let g,selected=-1,highlight=[],collected, busy=false,moves=0,seq=0,timer=0,done=false;
  const random=()=>{seq=(Math.imul(seq,1664525)+1013904223)>>>0;return seq%5};
  function reset(){
    clearTimeout(timer);g=[0,1,0,2,3, 1,0,2,3,4, 2,3,4,1,0, 3,1,4,0,2, 1,2,1,3,4];
    seq=52781;selected=-1;highlight=[];collected=[0,0,0,0,0];busy=false;moves=0;done=false;note.textContent=['Збери 3 листки.','Збери 3 листки та 3 іскри.','Збери листки, іскри та кристали.'][goalCount-1];draw();
  }
  function draw(removing=[]){
    board.replaceChildren();
    for(let i=0;i<g.length;i++){
      let t=types[g[i]],b=btn(t[1],()=>choose(i),'kla-tile kla-'+t[0]);b.setAttribute('aria-label',t[2]+' '+(1+Math.floor(i/N))+':'+(1+i%N));b.dataset.index=i;b.dataset.type=g[i];
      if(i===selected)b.classList.add('kla-selected');if(highlight.includes(i))b.classList.add('kla-hinted');if(removing.includes(i))b.classList.add('kla-clearing');board.append(b);
    }
    score.replaceChildren();
    for(let i=0;i<goalCount;i++){let goal=el('div','kla-goal kla-'+types[i][0]);goal.append(el('span','',types[i][1]),el('b','',Math.min(collected[i],3)+' / 3'),el('small','',types[i][2]));score.append(goal)}
    ctx.status.textContent='Ходів: '+moves;
  }
  function choose(i){
    if(busy||done||ctx.paused)return;
    highlight=[];
    if(i===selected){selected=-1;draw();return}
    if(selected<0||!adj(selected,i)){selected=i;draw();return}
    let a=selected;selected=-1;swap(g,a,i);
    if(!matches(g).length){swap(g,a,i);note.textContent='Цей обмін не утворює ряд. Спробуй інший!';draw();return}
    moves++;busy=true;resolve();
  }
  function resolve(depth=0){
    let found=matches(g);
    if(!found.length||depth>20){
      busy=false;highlight=[];draw();
      if(collected.slice(0,goalCount).every(c=>c>=3)){done=true;ctx.win({moves,cleared:collected.reduce((a,b)=>a+b,0)});return}
      if(!possibilities(g).length){note.textContent='Нові знаки!';reshuffle();}
      else note.textContent='Чудово! Збирай наступний знак.';
      return;
    }
    let gone=[...new Set(found.flat())];for(let i of gone)collected[g[i]]++;
    draw(gone);
    timer=setTimeout(()=>{
      for(let x=0;x<N;x++){
        let stack=[];for(let y=N-1;y>=0;y--)if(!gone.includes(y*N+x))stack.push(g[y*N+x]);
        while(stack.length<N)stack.push(random());
        for(let y=N-1;y>=0;y--)g[y*N+x]=stack[N-1-y];
      }
      draw();timer=setTimeout(()=>resolve(depth+1),120);
    },180);
  }
  function reshuffle(){
    let attempts=0;do{for(let i=0;i<g.length;i++){let t;do{t=random()}while((i%N>=2&&g[i-1]===t&&g[i-2]===t)||i>=2*N&&g[i-N]===t&&g[i-2*N]===t);g[i]=t}}while(!possibilities(g).length&&++attempts<100);draw()
  }
  function showHint(){
    if(busy||done)return;let options=possibilities(g);let goal=options.find(o=>o.colors.some(c=>c<goalCount&&collected[c]<3))||options[0];
    if(!goal){reshuffle();return}selected=-1;highlight=[goal.a,goal.b];note.textContent='Обміняй два підсвічені знаки.';draw();
  }
  reset();return {destroy(){clearTimeout(timer)},key(e){if(e.key==='h'||e.key==='H'){showHint();return true}return false}}
}
const shapes=[[[0,0],[1,0],[0,1],[1,1]],[[0,0],[1,0],[2,0],[1,1]],[[0,0],[0,1],[1,1],[2,1]],[[0,0],[1,0],[2,0],[3,0]],[[0,0],[1,0],[1,1],[2,1]]];
function makeBlocks(ctx){
 const W=6,H=8,targetRows=ctx.tier,board=el('div','kla-block-board'),control=el('div','kla-controls'),score=el('div','kla-goals'),note=el('p','kla-note','');
 const keys=el('div','kla-keys'),description=el('p','kla-instruction',`Заповни ${targetRows} ${targetRows===1?'горизонтальний ряд':'горизонтальні ряди'}. Пересувай і повертай блок, а коли готовий — опусти.`);
 ctx.body.append(board,control);control.append(description,score,note);
 keys.append(btn('←',()=>move(-1),'kla-arrow'),btn('↻',rotate,'kla-arrow'),btn('→',()=>move(1),'kla-arrow'),btn('↓ Опустити',drop,'kla-drop'));control.append(keys,btn('Заново',reset));
 let g,shape,x,y,kind,rows,sequence,done=false,interval=0,moves;
 function reset(){
   clearInterval(interval);g=Array.from({length:H},()=>Array(W).fill(0));
   for(let j=H-targetRows;j<H;j++)for(let k of [0,1,4,5])g[j][k]=(j+k)%2+2;
   rows=0;moves=0;sequence=0;done=false;note.textContent='Перший блок підходить у вільне місце. Золотий контур показує куди він впаде.';spawn();draw();interval=setInterval(()=>{if(!ctx.paused&&!done)step()},[4800,4000,3400][ctx.tier-1]);
 }
 function spawn(){
   kind=(ctx.tier===3&&sequence===1)?0:sequence%shapes.length;sequence++;shape=shapes[kind].map(a=>a.slice());x=kind===0?0:1;y=0;
   if(!fits(x,y,shape)){note.textContent='Місце закінчилося. Почни заново, коли готовий.';done=true;clearInterval(interval)}
 }
 function fits(nx,ny,s){return s.every(([a,b])=>nx+a>=0&&nx+a<W&&ny+b>=0&&ny+b<H&&!g[ny+b][nx+a])}
 function move(dx){if(done||ctx.paused)return;if(fits(x+dx,y,shape)){x+=dx;moves++;draw()}}
 function rotate(){if(done||ctx.paused)return;let h=Math.max(...shape.map(a=>a[1]));let s=shape.map(([a,b])=>[h-b,a]);for(let kick of [0,-1,1,-2,2])if(fits(x+kick,y,s)){x+=kick;shape=s;moves++;draw();break}}
 function step(){if(fits(x,y+1,shape)){y++;draw()}else lock()}
 function drop(){if(done||ctx.paused)return;while(fits(x,y+1,shape))y++;moves++;lock()}
 function lock(){
   for(let [a,b] of shape)g[y+b][x+a]=kind+1;
   let retained=g.filter(r=>r.some(a=>!a)),removed=H-retained.length;rows+=removed;
   while(retained.length<H)retained.unshift(Array(W).fill(0));g=retained;
   if(rows>=targetRows){done=true;clearInterval(interval);draw();ctx.win({moves,rows});return}
   if(removed)note.textContent='Чудово! Заповни ще один ряд.';spawn();draw();
 }
 function draw(){
   let gy=y;if(!done)while(fits(x,gy+1,shape))gy++;board.replaceChildren();
   for(let j=0;j<H;j++)for(let k=0;k<W;k++){
     let a=el('div','kla-block-cell'),value=g[j][k];
     if(!done&&shape.some(([u,v])=>k===x+u&&j===gy+v))a.classList.add('kla-ghost');
     if(!done&&shape.some(([u,v])=>k===x+u&&j===y+v)){value=kind+1;a.classList.add('kla-active')}
     if(value)a.classList.add('kla-stone-'+value);board.append(a);
   }
   score.textContent='Ряди: '+Math.min(rows,targetRows)+' / '+targetRows;
   ctx.status.textContent='Ходи: '+moves;
 }
 reset();return {destroy(){clearInterval(interval)},key(e){if(done||ctx.paused)return false;const map={ArrowLeft:()=>move(-1),ArrowRight:()=>move(1),ArrowUp:rotate,ArrowDown:step,' ':drop};if(map[e.key]){map[e.key]();return true}return false}}
}
function makeConduits(ctx){
 const W=4,H=4,board=el('div','kla-conduit-board'),control=el('div','kla-controls'),description=el('p','kla-instruction','Повертай камені дотиком, щоб з’єднати лівий і правий ліхтарі безперервною світлою стежкою.'),score=el('div','kla-goals'),note=el('p','kla-note','');
 ctx.body.append(board,control);control.append(description,score,note,el('div','kla-spacer'),btn('Підказка',hint),btn('Заново',reset));
 // Clockwise bits: north=1,east=2,south=4,west=8. End sockets are at left row 2, right row 3.
 const goal=[3,10,9,12,10,12,3,6,5,3,10,10,12,6,5,9], route=[4,5,9,10,11], dx=[0,1,0,-1],dy=[-1,0,1,0];
 let masks,highlight=-1,moves=0,done=false;
 const rotateMask=v=>((v<<1)&15)|(v>>3);
 function reset(){
  masks=goal.slice();for(let i of [5,9,10,4].slice(0,ctx.tier+1))masks[i]=rotateMask(rotateMask(rotateMask(masks[i])));
  highlight=-1;moves=0;done=false;note.textContent='Підказка покаже, який камінь повернути.';draw();
 }
 function connected(){
  let lit=new Set();if(!(masks[4]&8))return lit;
  let queue=[4];lit.add(4);
  while(queue.length){let a=queue.shift();for(let dir=0;dir<4;dir++)if(masks[a]&(1<<dir)){
   let x=a%W+dx[dir],y=Math.floor(a/W)+dy[dir];if(x<0||x>=W||y<0||y>=H)continue;let b=y*W+x;
   if(!lit.has(b)&&(masks[b]&(1<<((dir+2)%4)))){lit.add(b);queue.push(b)}
  }}
  return lit;
 }
 function turn(i){
  if(done||ctx.paused)return;highlight=-1;masks[i]=rotateMask(masks[i]);moves++;draw();
  if(connected().has(11)&&(masks[11]&2)){done=true;ctx.win({moves,links:connected().size})}
 }
 function hint(){
  if(done)return;highlight=route.find(i=>masks[i]!==goal[i]);if(highlight===undefined)highlight=-1;note.textContent='Поверни підсвічений камінь до збігу ліній.';draw();
 }
 function draw(){
  board.replaceChildren();const lit=connected();
  for(let i=0;i<masks.length;i++){
   const c=btn('',()=>turn(i),'kla-conduit');c.dataset.index=i;c.dataset.mask=masks[i];c.setAttribute('aria-label','Повернути камінь '+(1+Math.floor(i/W))+':'+(1+i%W));
   let art=DOC.createElementNS('http://www.w3.org/2000/svg','svg');art.setAttribute('viewBox','0 0 100 100');art.setAttribute('aria-hidden','true');
   let ends=[[50,0],[100,50],[50,100],[0,50]];
   for(let k=0;k<4;k++)if(masks[i]&(1<<k)){
    let line=DOC.createElementNS(art.namespaceURI,'path');line.setAttribute('d',`M50 50 L${ends[k][0]} ${ends[k][1]}`);line.setAttribute('stroke-width','15');line.setAttribute('stroke-linecap','round');line.setAttribute('stroke','currentColor');art.append(line);
   }
   let jewel=DOC.createElementNS(art.namespaceURI,'circle');jewel.setAttribute('cx','50');jewel.setAttribute('cy','50');jewel.setAttribute('r','11');jewel.setAttribute('fill','currentColor');art.append(jewel);
   c.append(art);if(lit.has(i))c.classList.add('kla-lit');if(i===4)c.classList.add('kla-start');if(i===11)c.classList.add('kla-end');if(i===highlight)c.classList.add('kla-hinted');board.append(c)
  }
  score.textContent=lit.has(11)&&(masks[11]&2)?'Ліхтарі з’єднано!':'Освітлено '+lit.size+' каменів';
  ctx.status.textContent='Ходи: '+moves;
 }
 reset();return {destroy(){},key(e){if(e.key==='h'||e.key==='H'){hint();return true}return false}}
}

function open(kind,opts={}){
 if(active)close('replace');
 const host=DOC.querySelector('#app')||DOC.body, overlay=el('section','kla-overlay');
 overlay.setAttribute('role','dialog');overlay.setAttribute('aria-modal','true');overlay.setAttribute('aria-label',opts.title||'Мінігра');
 const box=el('div','kla-window'),head=el('header','kla-header'),title=el('div','kla-heading'),status=el('span','kla-status',''),body=el('div','kla-body');
 title.append(el('small','kla-kicker','СТАРОДАВНЯ МАЙСТЕРНЯ'),el('h2','',opts.title|| (kind==='blocks'?'Кам’яна мозаїка':kind==='conduits'?'Ліхтарний шлях':'Знаки стихій')));
 head.append(title,status,btn('✕',()=>close('cancel'),'kla-exit'));box.append(head,body);overlay.append(box);host.append(overlay);
 const ctx={overlay,box,head,body,status,opts,kind,tier:Math.min(3,Math.max(1,parseInt(opts.tier)||2)),paused:false,won:false,awarded:false,
 win(result){if(ctx.won)return;ctx.won=true;const panel=el('div','kla-success');panel.append(el('div','kla-seal','✦'),el('h3','','Виконано!'),el('p','','Загадку розв’язано.'),btn('Продовжити',()=>{if(ctx.awarded)return;ctx.awarded=true;close('complete',result)},'kla-primary'));box.append(panel);panel.querySelector('button').focus({preventScroll:true})}};
 active=ctx;
 ctx.engine=kind==='blocks'?makeBlocks(ctx):kind==='conduits'?makeConduits(ctx):makeMatch(ctx);
 ctx.key=(event)=>{if(event.key==='Escape'){event.preventDefault();event.stopImmediatePropagation();close('cancel');return}if(!ctx.won&&ctx.engine.key(event)){event.preventDefault();event.stopImmediatePropagation()}};
 DOC.addEventListener('keydown',ctx.key,true);
 overlay.addEventListener('click',e=>e.stopPropagation());overlay.addEventListener('pointerdown',e=>e.stopPropagation());overlay.addEventListener('pointerup',e=>e.stopPropagation());
 return true;
}
function close(reason='cancel',result){
 let ctx=active;if(!ctx)return false;active=null;ctx.engine?.destroy();DOC.removeEventListener('keydown',ctx.key,true);ctx.overlay.remove();
 try{if(reason==='complete')ctx.opts.onComplete?.(result)}finally{ctx.opts.onClose?.(reason)}
 return true;
}
window.KLArcade=Object.freeze({open,close,pause(v=true){if(active)active.paused=!!v},isOpen(){return !!active}});
})();
