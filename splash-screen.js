/* The boot path calls set(w) after restoring #app's markup and before launching
   the engine. Painting is a synchronous DOM operation; image fetch/decode is
   done by the browser independently and is never awaited by game loading. */
(function(){
 'use strict';
 const scenes=[
  {file:'splash/w0.webp',pos:'50% 50%'},
  {file:'splash/w1.webp',pos:'50% 48%'},
  {file:'splash/w2.webp',pos:'50% 49%'},
  {file:'splash/w3.webp',pos:'50% 47%'},
  {file:'splash/w4.webp',pos:'50% 48%'}
 ];
 function set(w){
   const n=Number.isInteger(w)&&w>=0&&w<scenes.length?w:0;
   const l=document.getElementById('load');if(!l)return;
   const d=scenes[n];
   l.style.setProperty('--kl-splash-image','url("'+d.file+'?v=20270101")');
   l.style.setProperty('--kl-splash-position',d.pos);
   l.dataset.splashWorld=String(n);
 }
 window.KLSplash={set};
})();
