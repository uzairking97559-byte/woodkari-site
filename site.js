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
  /* the search list is one file for all pages, fetched when search is first opened */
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

  /* product gallery: arrows + small pictures */
  $$('.galw.has-th').forEach(function(w){var g=$('.gal',w),th=$$('.th',w),pv=$('.gprev',w),nx=$('.gnext',w),n=th.length,cur=0,lock=0;
    function show(i,smooth){i=Math.max(0,Math.min(n-1,i));lock=Date.now()+700;mark(i);g.scrollTo({left:i*g.clientWidth,behavior:(smooth&&!rm)?'smooth':'auto'})}
    function mark(i){if(i===cur)return;cur=i;th.forEach(function(t,j){t.classList.toggle('on',j===i);if(j===i)t.setAttribute('aria-current','true');else t.removeAttribute('aria-current')});
      pv.disabled=i===0;nx.disabled=i===n-1;var t=th[i];if(t&&t.scrollIntoView)t.scrollIntoView({block:'nearest',inline:'nearest'})}
    th.forEach(function(t,j){t.addEventListener('click',function(){show(j,true)})});
    pv.addEventListener('click',function(){show(cur-1,true)});nx.addEventListener('click',function(){show(cur+1,true)});
    var tk;g.addEventListener('scroll',function(){clearTimeout(tk);tk=setTimeout(function(){if(Date.now()<lock)return;mark(Math.round(g.scrollLeft/Math.max(1,g.clientWidth)))},80)},{passive:true});
    w.addEventListener('keydown',function(ev){if(ev.key==='ArrowRight'){show(cur+1,true)}else if(ev.key==='ArrowLeft'){show(cur-1,true)}});
  });

  /* a card's "Price on WhatsApp" button opens WhatsApp with that design; the rest of the card still opens its page */
  $$('a.p .pr.ask').forEach(function(b){var a=b.closest('a.p'),h=$('h3',a);if(!h)return;
    var m=/(?:^|\/)design-([a-z0-9-]+)\.html/.exec(a.getAttribute('href')||''),name=h.textContent.trim();
    var what=m?'design '+m[1].toUpperCase()+': '+name:name;
    b.setAttribute('role','link');b.setAttribute('tabindex','0');b.setAttribute('aria-label','Ask the price of '+what+' on WhatsApp');
    function go(ev){ev.preventDefault();ev.stopPropagation();
      var w=d.createElement('a');w.href='https://wa.me/916397121223?text='+encodeURIComponent('Hello Woodkari, please send me the price of '+what+'.\nQuantity:\nMy city and PIN code: ');
      w.hidden=true;d.body.appendChild(w);w.click();w.parentNode.removeChild(w)} /* a real link, so the click is counted like any WhatsApp link */
    b.addEventListener('click',go);
    b.addEventListener('keydown',function(ev){if(ev.key==='Enter')go(ev)})});

  /* My list: shortlist of designs kept in this browser; one WhatsApp or mail message with codes, names, pieces and city */
  (function(){
    var KEY='wk_list',MAX=40,DEF=25,MINS={"OW-16":[25,"sets"],"OW-25":[25,"sets"],"PX-03":[25,"sets"],"BS-1":[25,"sets"],"BS-2":[25,"sets"],"BS-3":[25,"sets"],"BS-4":[25,"sets"],"BS-5":[25,"sets"],"BS-6":[25,"sets"],"BS-7":[25,"sets"],"CS-1":[25,"sets"],"NP-04":[500,"sets"],"NP-06":[12,"sets"],"NP-08":[25,"sets"],"NP-09":[25,"sets"],"NP-10":[25,"sets"],"NP-11":[500,"pieces"],"NP-12":[500,"pieces"],"N100-024":[25,"sets"],"N100-026":[25,"sets"],"N100-033":[25,"sets"],"N100-041":[25,"sets"],"N100-049":[25,"sets"],"N100-054":[25,"sets"],"N100-055":[25,"sets"],"N100-057":[25,"sets"],"N100-058":[25,"sets"],"N100-060":[25,"sets"],"N100-061":[25,"sets"],"N100-093":[25,"sets"],"N100-097":[25,"sets"],"NP-03":[500,"sets"],"NP-35":[25,"sets"],"SB-011":[25,"sets"],"SB-067":[25,"sets"],"SB-084":[25,"sets"],"SB-091":[25,"sets"],"SB-096":[25,"sets"],"SB-109":[25,"sets"],"SB-110":[25,"sets"],"SB-111":[25,"sets"],"DR-18":[25,"sets"],"DR-23":[25,"sets"],"DR-37":[25,"sets"],"DR-39":[25,"sets"],"UZ-005":[25,"sets"],"UZ-008":[25,"sets"],"UZ-009":[25,"sets"],"UZ-014":[25,"sets"],"UZ-024":[25,"sets"],"UZ-029":[25,"sets"],"UZ-035":[25,"sets"],"UZ-041":[25,"sets"],"UZ-046":[25,"sets"],"UZ-065":[25,"sets"],"UZ-071":[25,"sets"],"UZ-075":[25,"sets"],"UZ-079":[25,"sets"],"UZ-081":[25,"sets"],"UZ-092":[25,"sets"],"UZ-094":[25,"sets"],"UZ-097":[25,"sets"],"UZ-098":[25,"sets"],"UZ-106":[25,"sets"],"UZ-111":[25,"sets"],"UZ-115":[25,"sets"],"UZ-122":[25,"sets"],"UZ-126":[25,"sets"],"UZ-128":[25,"sets"],"UZ-132":[25,"sets"],"UZ-136":[25,"sets"],"UZ-140":[25,"sets"],"UZ-142":[25,"sets"],"UZ-153":[25,"sets"],"IC-1":[1,"pieces"],"IC-2":[1,"pieces"],"IC-3":[1,"pieces"],"IC-4":[1,"pieces"],"IC-5":[1,"pieces"],"IC-6":[1,"pieces"],"IC-7":[1,"pieces"],"OW-38":[1,"pieces"],"OW-39":[1,"pieces"],"OW-40":[1,"pieces"],"OW-41":[1,"pieces"],"OW-42":[1,"pieces"],"OW-43":[1,"pieces"]},store; /* MINS: designs whose page states another minimum or counts sets */
    try{store=window.localStorage;store.setItem(KEY+'_t','1');store.removeItem(KEY+'_t')}catch(_){return} /* storage blocked: the page stays as it is */
    if(!window.HTMLDialogElement)return;
    function min(c){return MINS[c]?MINS[c][0]:DEF}
    function low(c){return min(c)===DEF?10:min(c)} /* a first order of 10 pieces of one design works */
    function unit(c){return MINS[c]?MINS[c][1]:'pieces'}
    function qty(c,v){v=parseInt(v,10);return v>=low(c)?v:min(c)} /* never below the design's own minimum */
    function load(){var o={items:[],city:''};try{var j=JSON.parse(store.getItem(KEY)||'{}');
        o.items=(j.items||[]).filter(function(x){return x&&typeof x.c==='string'&&typeof x.n==='string'});o.city=String(j.city||'');
        o.items.forEach(function(x){x.q=qty(x.c,x.q)})}catch(_){}return o}
    function save(o){try{store.setItem(KEY,JSON.stringify(o))}catch(_){}}
    function at(o,c){for(var i=0;i<o.items.length;i++)if(o.items[i].c===c)return i;return -1}
    function codeOf(href){var m=/(?:^|\/)design-([a-z0-9-]+)\.html/.exec(href||'');return m?m[1].toUpperCase():''}
    function el(t,cls,txt){var x=d.createElement(t);if(cls)x.className=cls;if(txt!=null)x.textContent=txt;return x}

    var picks=[];
    function addBtn(into,after,code,name,img){var b=el('button','wkl-add','Add to list');b.type='button';b.setAttribute('data-c',code);
      if(after)after.parentNode.insertBefore(b,after.nextSibling);else into.appendChild(b);
      b.addEventListener('click',function(ev){ev.preventDefault();ev.stopPropagation();var o=load(),i=at(o,code);
        if(i>=0)o.items.splice(i,1);else{if(o.items.length>=MAX){alert('Your list has '+MAX+' designs. Please send it first, then start a new one.');return}o.items.push({c:code,n:name,i:img,q:min(code)})}
        save(o);paint()});
      picks.push(b)}
    $$('a.p[href]').forEach(function(a){var c=codeOf(a.getAttribute('href')),h=$('h3',a),im=$('img',a);
      if(c&&h){addBtn(a,null,c,h.textContent.trim(),im?im.getAttribute('src'):'')}});
    var pc=codeOf(location.pathname),row=$('.buy .row'),h1=$('.buy h1'),gi=$('.gal img');
    if(pc&&row&&h1)addBtn(null,row,pc,h1.textContent.trim(),gi?gi.getAttribute('src').replace(/\.webp$/,'-600.webp'):'');

    var bar=el('div','wkl-bar');bar.hidden=true;
    var open=el('button','btn pri');open.type='button';bar.appendChild(open);d.body.appendChild(bar);
    var dg=el('dialog','wkl');dg.setAttribute('aria-label','My list');
    dg.innerHTML='<div class="wkl-in"><div class="wkl-hd"><h2>My list</h2><button type="button" class="wkl-x" data-shut>Close</button></div>'
      +'<label class="wkl-city">Your city<input type="text" autocomplete="address-level2" maxlength="60"></label>'
      +'<ul></ul>'
      +'<div class="wkl-ft"><a class="btn pri" data-wkl="wa">Send on WhatsApp</a><a class="btn line" data-wkl="mail">Send by mail</a></div>'
      +'<p class="wkl-note">We reply with the rate and the minimum number of pieces for each design. This list is saved only in this browser.</p>'
      +'<button type="button" class="wkl-x" data-clear>Clear list</button></div>';
    d.body.appendChild(dg);
    var ul=$('ul',dg),city=$('.wkl-city input',dg),wab=$('[data-wkl=wa]',dg),ml=$('[data-wkl=mail]',dg);

    function links(){var o=load(),ad=false;try{ad=sessionStorage.getItem('wkad')==='1'}catch(_){}
      var t=['Hello Woodkari, '+(ad?'I found you on Google. ':'')+'please send me the rate for these designs.'];
      o.items.forEach(function(x,i){t.push((i+1)+'. '+x.c+' '+x.n+' - '+x.q+' '+(x.q==1?unit(x.c).slice(0,-1):unit(x.c)))});
      t.push('City: '+o.city.trim());var body=t.join('\n');
      wab.href='https://wa.me/916397121223?text='+encodeURIComponent(body);
      ml.href='mailto:sales@woodkariexports.com?subject='+encodeURIComponent('Rate for '+o.items.length+(o.items.length===1?' design':' designs'))+'&body='+encodeURIComponent(body.replace(/\n/g,'\r\n'))}

    function rows(){var o=load();ul.textContent='';
      o.items.forEach(function(x){var li=el('li'),im=el('img'),a=el('a',null,x.n),q=el('div','wkl-q'),u=unit(x.c),lb=el('label',null,u==='sets'?'Sets':'Pieces'),inp=el('input'),rm=el('button','wkl-x','Remove');
        im.src=x.i||'';im.alt='';a.href='design-'+x.c.toLowerCase()+'.html';a.appendChild(el('small',null,'Design '+x.c));
        inp.type='number';inp.min=low(x.c);inp.inputMode='numeric';inp.value=x.q;lb.appendChild(inp);rm.type='button';rm.setAttribute('aria-label','Remove design '+x.c);
        function set(v){var n=load(),i=at(n,x.c);if(i<0)return;n.items[i].q=v;save(n);links()}
        inp.addEventListener('input',function(){var v=parseInt(inp.value,10);if(v>=low(x.c))set(v)});
        inp.addEventListener('change',function(){var v=qty(x.c,inp.value);inp.value=v;set(v)});
        rm.addEventListener('click',function(){var n=load(),i=at(n,x.c);if(i>=0)n.items.splice(i,1);save(n);paint();rows();if(!n.items.length)dg.close()});
        q.appendChild(lb);q.appendChild(rm);if(min(x.c)>1)q.appendChild(el('small','wkl-min','Minimum '+min(x.c)+' '+u+(low(x.c)<min(x.c)?'; a first order of '+low(x.c)+' works':'')));li.appendChild(im);li.appendChild(a);li.appendChild(q);ul.appendChild(li)});
      city.value=o.city;links()}

    /* the bar sits above the price bar of a design page, and pushes the floating WhatsApp button up */
    function place(){var on=!bar.hidden,st=$('.stick'),sh=st?st.offsetHeight:0,f=$('.fab');
      bar.style.bottom=sh+'px';if(f)f.style.marginBottom=on?bar.offsetHeight+'px':'';
      d.body.style.paddingBottom=on?(sh+bar.offsetHeight)+'px':''}
    function paint(){var o=load(),n=o.items.length;
      picks.forEach(function(b){var on=at(o,b.getAttribute('data-c'))>=0;b.textContent=on?'Added (tap to remove)':'Add to list';b.setAttribute('aria-pressed',on?'true':'false')});
      open.textContent='My list ('+n+')';bar.hidden=!n;place()}

    open.addEventListener('click',function(){rows();dg.showModal()});
    dg.addEventListener('click',function(ev){if(ev.target===dg||ev.target.closest('[data-shut]'))dg.close()});
    $('[data-clear]',dg).addEventListener('click',function(){if(!confirm('Remove all designs from your list?'))return;var o=load();o.items=[];save(o);paint();dg.close()});
    city.addEventListener('input',function(){var o=load();o.city=city.value;save(o);links()});
    addEventListener('resize',place);
    addEventListener('pageshow',paint); /* back button: show what is in the list now */
    addEventListener('storage',function(ev){if(ev.key===KEY){paint();if(dg.open)rows()}});
    paint();
  })();
})();
(function(){
  var box=document.querySelector('.askbox');if(!box)return;
  var head=box.getAttribute('data-head'),code=box.getAttribute('data-code'),q='';
  var other=box.querySelector('.ask-n'),city=box.querySelector('.ask-c'),mail=box.querySelector('.ask-mail');
  var links=document.querySelectorAll('.buy .row a[href*="wa.me/"], .stick a[href*="wa.me/"]');
  var chips=box.querySelectorAll('[data-q]');
  function put(){
    var m=/^\s*(\d[\d,]*)\s*(pcs?|pieces?|sets?)?\s*$/i.exec(other.value),typed=m?m[1].replace(/,/g,'').replace(/^0+/,''):'';
    var n=q==='other'?typed:q,c=city.value.replace(/\s+/g,' ').trim();
    var text=head+'\nQuantity: '+(n||'not chosen yet')+'\nMy city and PIN code: '+(c||'I will send it');
    var ad='';try{if(sessionStorage.getItem('wkad')==='1')ad='\nI found you on Google.'}catch(x){}
    for(var i=0;i<links.length;i++){links[i].setAttribute('data-picked','1');links[i].setAttribute('href',links[i].getAttribute('href').split('?')[0]+'?text='+encodeURIComponent(text+ad))}
    mail.setAttribute('href',mail.getAttribute('href').split('&body=')[0]+'&body='+encodeURIComponent(text.replace(/\n/g,'\r\n')));
  }
  Array.prototype.forEach.call(chips,function(b){b.addEventListener('click',function(){
    var v=b.getAttribute('data-q');q=q===v?'':v;
    Array.prototype.forEach.call(chips,function(x){x.setAttribute('aria-pressed',x.getAttribute('data-q')===q?'true':'false')});
    other.hidden=q!=='other';if(q==='other')other.focus();
    put();
  })});
  other.addEventListener('input',put);city.addEventListener('input',put);
})();
