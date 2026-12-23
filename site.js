(function(){
  var d=document,rm=matchMedia('(prefers-reduced-motion: reduce)').matches;
  function $(s,r){return (r||d).querySelector(s)}
  function $$(s,r){return Array.prototype.slice.call((r||d).querySelectorAll(s))}

  /* header: shadow + tabs tuck away on the way down */
  var hd=$('.hd'),ly=scrollY,run=0,quiet=0; /* quiet: our own jumps (chips, drawer) never tuck the chip row */
  if(hd)addEventListener('scroll',function(){var y=scrollY,dy=y-ly;ly=y;
    if(Date.now()<quiet){run=0;hd.classList.remove('min');hd.classList.toggle('sc',y>8);return}
    run=(dy>0)===(run>0)?run+dy:dy; /* distance covered in the current direction */
    if(y<=220||run<-24)hd.classList.remove('min');else if(run>48)hd.classList.add('min');
    hd.classList.toggle('sc',y>8)},{passive:true});

  d.addEventListener('touchstart',function(){},{passive:true}); /* lets :active work on iOS */

  /* menu and search */
  function dlg(btn,id,onopen){var b=$(btn),g=d.getElementById(id);if(!b||!g||!g.showModal)return;
    b.addEventListener('click',function(){g.showModal();b.setAttribute('aria-expanded','true');if(onopen)onopen(g)});
    g.addEventListener('close',function(){b.setAttribute('aria-expanded','false')});
    g.addEventListener('click',function(ev){if(ev.target===g||ev.target.closest('[data-close]')||ev.target.closest('a'))g.close()});}
  dlg('.menu','drawer',function(g){var m=$('.dm',g);if(!m)return;m.classList.remove('on');$$('.dm .sub',g).forEach(function(p){p.classList.remove('on');p.inert=true});$('.p0',g).inert=false});
  $$('.dm [data-pane]').forEach(function(a){a.addEventListener('click',function(ev){var p=d.getElementById(a.dataset.pane),m=a.closest('.dm');if(!p)return;
    ev.preventDefault();ev.stopPropagation();m.classList.add('on');p.classList.add('on');p.inert=false;$('.p0',m).inert=true;p.scrollTop=0;var f=$('.dm-back',p);if(f)f.focus({preventScroll:true})})});
  $$('.dm-back').forEach(function(bk){bk.addEventListener('click',function(ev){ev.stopPropagation();var p=bk.closest('.pane'),m=bk.closest('.dm');
    m.classList.remove('on');p.classList.remove('on');p.inert=true;var t=$('.p0',m);t.inert=false;var a=$('[data-pane="'+p.id+'"]',t);if(a)a.focus({preventScroll:true})})});
  /* the search list is one file for all pages, fetched when search is first opened (audit F595) */
  var sd=d.getElementById('srch'),items=null,busy=0,list=$('.sr-list'),inp=$('.sr-bar input'),none=$('.sr-none');
  function say(t){if(none&&none.firstChild)none.firstChild.textContent=t}
  function load(){if(busy||!sd)return;busy=1;
    fetch(sd.getAttribute('data-sx')).then(function(r){if(!r.ok)throw 0;return r.json()}).then(function(j){items=j;say('Nothing by that name. ');render(inp?inp.value:'')})
    .catch(function(){busy=0;say('Search could not load. ');if(none)none.hidden=false});}
  function render(q){if(!list)return;q=(q||'').trim().toLowerCase();list.textContent='';var n=0;
    if(!items){if(none)none.hidden=true;load();return}
    items.forEach(function(it){if(q&&(it.n+' '+it.s).toLowerCase().indexOf(q)<0)return;n++;
      var li=d.createElement('li'),a=d.createElement('a'),im=d.createElement('img'),sp=d.createElement('span'),b=d.createElement('b'),sm=d.createElement('small');
      a.href=it.u;im.src=it.i;im.alt='';im.width=56;im.height=56;im.loading='lazy';b.textContent=it.n;sm.textContent=it.s;
      sp.appendChild(b);sp.appendChild(sm);a.appendChild(im);a.appendChild(sp);li.appendChild(a);list.appendChild(li)});
    if(none)none.hidden=n>0;}
  dlg('.search','srch',function(){render('');if(inp){inp.value='';inp.focus()}});
  var hb=$('.hd-sb input'),sg=d.getElementById('srch');
  if(hb&&sg&&sg.showModal){var go=function(){if(sg.open)return;var v=hb.value;sg.showModal();render(v);if(inp){inp.value=v;inp.focus()}hb.value=''};hb.addEventListener('focus',go);hb.addEventListener('input',go)}
  if(inp){inp.addEventListener('input',function(){render(inp.value)});inp.addEventListener('keydown',function(ev){if(ev.key==='Escape'){ev.preventDefault();d.getElementById('srch').close()}})}

  /* long lists: the first 8 or 24 of a group, then a "Show all" button. Without this script every card is visible */
  var boxes=$$('[data-more]');
  function openBox(box,keep){box.classList.remove('cut');var w=$('.more-w',box);if(w)w.hidden=true;
    if(keep!==false){try{var st=history.state||{},o=st.open||[];if(o.indexOf(box.id)<0)o.push(box.id);history.replaceState({open:o},'')}catch(_){}}}
  boxes.forEach(function(box){var w=$('.more-w',box);if(!w)return;box.classList.add('cut');w.hidden=false;
    $('button',w).addEventListener('click',function(){var first=$$('.grid>.p',box)[+box.dataset.more];openBox(box);if(first)first.focus({preventScroll:true})})});
  try{((history.state||{}).open||[]).forEach(function(id){var b=d.getElementById(id);if(b)openBox(b,false)})}catch(_){}
  /* a link to #UZ-002 or to an older group name (#g-...) still lands on the right piece */
  function toHash(){var id='';try{id=decodeURIComponent(location.hash.slice(1))}catch(_){}
    var t=id&&d.getElementById(id);if(!t||!boxes.length)return;
    if(t.dataset.go)t=d.getElementById(t.dataset.go)||t;
    var box=t.closest('[data-more]');if(box&&box.classList.contains('cut')&&!t.offsetParent)openBox(box);
    requestAnimationFrame(function(){t.scrollIntoView({block:'start',behavior:'instant'})})}
  if(boxes.length){addEventListener('hashchange',toHash);if(location.hash)addEventListener('load',toHash);toHash()}

  /* the workshop clip (silent) plays only while it is on screen */
  var wc=$('[data-ws-clip]');
  if(wc&&!rm&&'IntersectionObserver' in window){new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){var p=wc.play();if(p&&p.catch)p.catch(function(){})}else wc.pause()})},{threshold:.4}).observe(wc)}

  /* the floating WhatsApp button steps aside where a WhatsApp button is already on screen */
  var fab=$('.fab');
  if(fab&&'IntersectionObserver' in window){var near=[],fo=new IntersectionObserver(function(es){es.forEach(function(en){var i=near.indexOf(en.target);
      if(en.isIntersecting&&i<0)near.push(en.target);else if(!en.isIntersecting&&i>=0)near.splice(i,1)});fab.classList.toggle('off',near.length>0)});
    $$('.end,.ft').forEach(function(x){fo.observe(x)});}

  /* product gallery: arrows + small pictures (owner 16 Nov) */
  $$('.galw.has-th').forEach(function(w){var g=$('.gal',w),th=$$('.th',w),pv=$('.gprev',w),nx=$('.gnext',w),n=th.length,cur=0,lock=0;
    function show(i,smooth){i=Math.max(0,Math.min(n-1,i));lock=Date.now()+700;mark(i);g.scrollTo({left:i*g.clientWidth,behavior:(smooth&&!rm)?'smooth':'auto'})}
    function mark(i){if(i===cur)return;cur=i;th.forEach(function(t,j){t.classList.toggle('on',j===i);if(j===i)t.setAttribute('aria-current','true');else t.removeAttribute('aria-current')});
      pv.disabled=i===0;nx.disabled=i===n-1;var t=th[i];if(t&&t.scrollIntoView)t.scrollIntoView({block:'nearest',inline:'nearest'})}
    th.forEach(function(t,j){t.addEventListener('click',function(){show(j,true)})});
    pv.addEventListener('click',function(){show(cur-1,true)});nx.addEventListener('click',function(){show(cur+1,true)});
    var tk;g.addEventListener('scroll',function(){clearTimeout(tk);tk=setTimeout(function(){if(Date.now()<lock)return;mark(Math.round(g.scrollLeft/Math.max(1,g.clientWidth)))},80)},{passive:true});
    w.addEventListener('keydown',function(ev){if(ev.key==='ArrowRight'){show(cur+1,true)}else if(ev.key==='ArrowLeft'){show(cur-1,true)}});
  });
})();
