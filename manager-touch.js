/* The phone game rotates its entire app by 90 degrees in portrait. Native touch
   scrolling in a transformed nested pane is inconsistent on small Chromium
   screens. Translate a drag only inside the open management scroll pane;
   ordinary taps and all landscape/desktop scrolling stay native. */
(()=>{
 const selectors='#mgr .mgrBody,#progress,#tal #tv,#tal #ti_,#craft #cg,#aut ul,#worldDecision .wd-panel,#arcadeHub .arcHub';
 let active=null,block=null;
 const pane=e=>{
  const p=e.target instanceof Element&&e.target.closest(selectors);
  return p&&p.closest('#app.turn')&&p.closest('.dlg.on')&&p.scrollHeight>p.clientHeight+1?p:null;
 };
 document.addEventListener('pointerdown',e=>{
  if(e.pointerType!=='touch'||!e.isPrimary)return;
  block=null;
  const p=pane(e);
  if(p)active={p,id:e.pointerId,x:e.clientX,y:e.clientY,top:p.scrollTop,drag:false};
 },true);
 document.addEventListener('pointermove',e=>{
  const a=active;if(!a||a.id!==e.pointerId)return;
  const dx=e.clientX-a.x,dy=e.clientY-a.y;
  if(!a.drag){
   if(Math.abs(dx)<8)return;
   if(Math.abs(dy)>Math.abs(dx)*1.35){active=null;return}
   a.drag=true;
   try{a.p.setPointerCapture(e.pointerId)}catch{}
  }
  a.p.scrollTop=a.top+dx;
  e.preventDefault();
 },{capture:true,passive:false});
 const end=e=>{
  const a=active;if(!a||a.id!==e.pointerId)return;
  if(a.drag){block={p:a.p,until:performance.now()+300};e.preventDefault()}
  try{if(a.p.hasPointerCapture(e.pointerId))a.p.releasePointerCapture(e.pointerId)}catch{}
  active=null;
 };
 document.addEventListener('pointerup',end,{capture:true,passive:false});
 document.addEventListener('pointercancel',end,{capture:true,passive:false});
 document.addEventListener('click',e=>{
  if(block&&performance.now()<block.until&&block.p.contains(e.target)){
   e.preventDefault();e.stopImmediatePropagation();block=null;
  }
 },true);
 addEventListener('resize',()=>{active=null;block=null});
})();
