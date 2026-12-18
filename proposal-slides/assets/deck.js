(function(){
  var stage=document.getElementById('stage');
  var slides=[].slice.call(document.querySelectorAll('.slide'));
  var cur=0, root=document.documentElement;
  function fa(n){return String(n).replace(/[0-9]/g,function(d){return '۰۱۲۳۴۵۶۷۸۹'[d]});}
  function fit(){
    var s=Math.min(window.innerWidth/1280,window.innerHeight/720);
    var x=(window.innerWidth-1280*s)/2,y=(window.innerHeight-720*s)/2;
    stage.style.transform='translate('+x+'px,'+y+'px) scale('+s+')';
  }
  // shrink content until it fits its box (long Persian paragraphs vary a lot between fonts)
  function autofit(sl){
    var b=sl.querySelector('.body'); if(!b) return;
    var k=1; b.style.setProperty('--k',k);
    var n=0;
    while((b.scrollHeight>b.clientHeight+1||b.scrollWidth>b.clientWidth+1)&&k>0.45&&n<30){k-=0.03;b.style.setProperty('--k',k.toFixed(2));n++;}
    sl.setAttribute('data-fit',k.toFixed(2));
    sl.setAttribute('data-overflow',(b.scrollHeight>b.clientHeight+1)?'1':'0');
  }
  function show(i){
    cur=Math.max(0,Math.min(slides.length-1,i));
    slides.forEach(function(s,j){s.classList.toggle('active',j===cur)});
    var sl=slides[cur]; autofit(sl);
    var sec=sl.getAttribute('data-sec');
    [].forEach.call(document.querySelectorAll('.menu a'),function(a){a.classList.toggle('on',a.getAttribute('data-sec')===sec)});
    [].forEach.call(document.querySelectorAll('.counter'),function(c){c.textContent=fa(cur+1)+' / '+fa(slides.length)});
    try{history.replaceState(null,'','#'+(cur+1))}catch(e){}
  }
  window.__deck={show:show,count:function(){return slides.length},fit:autofit,all:function(){return slides}};
  document.addEventListener('keydown',function(e){
    var k=e.key;
    if(k==='ArrowLeft'||k==='PageDown'||k===' '||k==='Enter')show(cur+1);
    else if(k==='ArrowRight'||k==='PageUp'||k==='Backspace')show(cur-1);
    else if(k==='Home')show(0); else if(k==='End')show(slides.length-1);
    else if(k==='f'||k==='F')toggleFs(); else if(k==='t'||k==='T')toggleTheme();
  });
  function toggleFs(){try{if(document.fullscreenElement)document.exitFullscreen();else document.documentElement.requestFullscreen()}catch(e){}}
  function toggleTheme(){
    var t=root.getAttribute('data-theme')==='dark'?'light':'dark'; root.setAttribute('data-theme',t);
    try{localStorage.setItem('deck-theme',t)}catch(e){}
    slides.forEach(function(s){if(s.classList.contains('active'))autofit(s)});
  }
  document.addEventListener('click',function(e){
    var t=e.target.closest('[data-go],[data-act]'); if(!t)return;
    if(t.hasAttribute('data-go'))show(parseInt(t.getAttribute('data-go'),10));
    else{var a=t.getAttribute('data-act');
      if(a==='next')show(cur+1); else if(a==='prev')show(cur-1); else if(a==='theme')toggleTheme(); else if(a==='fs')toggleFs();}
  });
  window.addEventListener('resize',fit);
  try{var st=localStorage.getItem('deck-theme'); if(st&&!root.hasAttribute('data-forced'))root.setAttribute('data-theme',st);}catch(e){}
  fit();
  var h=parseInt((location.hash||'').slice(1),10);
  var go=function(){show(isNaN(h)?0:h-1)};
  if(document.fonts&&document.fonts.ready)document.fonts.ready.then(go);else go();
})();
