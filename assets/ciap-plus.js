/* CIAP — compléments PR 01 : défilement de l'accueil, formulaires, filtre de l'agenda */
(function(){
  var hs=document.querySelector('.hs');
  if(hs){
    var sl=[].slice.call(hs.querySelectorAll('.hs-slide')),dots=[].slice.call(hs.querySelectorAll('.hs-dot')),pb=hs.querySelector('.hs-pause'),i=0,t=null;
    var reduit=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches,pause=reduit;
    function go(n){i=(n+sl.length)%sl.length;sl.forEach(function(s,k){s.classList.toggle('on',k===i);s.setAttribute('aria-hidden',k!==i)});dots.forEach(function(d,k){d.classList.toggle('on',k===i)});hs.classList.toggle('s2',i===1);hs.classList.toggle('s3',i===2);}
    function run(){clearInterval(t);if(!pause)t=setInterval(function(){go(i+1)},10000);}
    dots.forEach(function(d,k){d.addEventListener('click',function(){go(k);run()})});
    if(pb){if(pause)hs.classList.add('still');pb.addEventListener('click',function(){pause=!pause;hs.classList.toggle('still',pause);pb.textContent=pause?'▶':'❚❚';pb.setAttribute('aria-label',pause?'Relancer le défilement':'Mettre en pause le défilement');run()});if(reduit)pb.textContent='▶';}
    hs.addEventListener('mouseenter',function(){clearInterval(t)});hs.addEventListener('mouseleave',run);
    hs.addEventListener('focusin',function(){clearInterval(t)});
    go(0);run();
  }
  var pf=document.getElementById('pf');
  if(pf)pf.addEventListener('submit',function(e){e.preventDefault();var d=new FormData(pf),b=(pf.dataset.pre||'Annonce proposée via ciapphilo.org')+'\n\n';
    pf.querySelectorAll('label').forEach(function(l){var x=l.querySelector('input,select,textarea');if(x&&x.name)b+=l.firstChild.textContent.replace('*','').trim()+' : '+(d.get(x.name)||'')+'\n';});
    location.href='mailto:'+(pf.dataset.to||'contact@ciapphilo.org')+'?subject='+encodeURIComponent('African Philosophy Diffusion — '+d.get('titre'))+'&body='+encodeURIComponent(b);});
  /* carte de l'accueil : société au survol ou au toucher, clic vers l'Observatoire */
  document.querySelectorAll('.hm').forEach(function(hm){
    var tip=hm.querySelector('.hm-tip'),cur=null,en=document.documentElement.lang==='en';
    function show(p){var r=hm.getBoundingClientRect(),b=p.getBoundingClientRect();
      var n=p.getAttribute('aria-label').split(' : ')[0],xs=p.dataset.tip.split(' | ');
      tip.innerHTML='<b>'+n+'</b>'+xs.map(function(x){return x.replace(/ — FISP$/,' <em>('+(en?'FISP member':'membre de la FISP')+')</em>')}).join('<br>')+'<small>'+(en?'Click to explore the Observatory':'Cliquer pour explorer l’Observatoire')+'</small>';
      tip.hidden=false;tip.style.left=(b.left+b.width/2-r.left)+'px';tip.style.top=(b.top-r.top)+'px';
      if(cur)cur.classList.remove('act');cur=p;p.classList.add('act');}
    function hide(){tip.hidden=true;if(cur)cur.classList.remove('act');cur=null;}
    hm.querySelectorAll('.c[data-tip]').forEach(function(p){
      p.addEventListener('mouseenter',function(){show(p)});p.addEventListener('focus',function(){show(p)});
      p.addEventListener('mouseleave',hide);p.addEventListener('blur',hide);
      p.addEventListener('click',function(e){if(e.pointerType==='touch'||e.pointerType==='pen'){if(cur!==p){show(p);return;}}location.href=hm.dataset.href;});
      p.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();location.href=hm.dataset.href;}});});
  });
  /* adhésion : manifestation d'intérêt envoyée par la messagerie */
  var mi=document.getElementById('mi');
  if(mi)mi.addEventListener('submit',function(e){e.preventDefault();var d=new FormData(mi),en=document.documentElement.lang==='en';
    var b=(en?'Expression of interest submitted via ciapphilo.org':'Manifestation d’intérêt envoyée depuis ciapphilo.org')+'\n\n';
    mi.querySelectorAll('label[for]').forEach(function(l){var x=document.getElementById(l.getAttribute('for'));if(x&&x.name)b+=l.textContent.trim()+' : '+(d.get(x.name)||'')+'\n';});
    b=(d.get('qui')||'')+'\n'+b;
    location.href='mailto:'+mi.dataset.to+'?subject='+encodeURIComponent((en?'Expression of interest — ':'Manifestation d’intérêt — ')+(d.get('institution')||d.get('nom')||''))+'&body='+encodeURIComponent(b);});
  /* dates limites : compte à rebours, échéances passées retirées */
  (function(){var auj=new Date().toISOString().slice(0,10),en=document.documentElement.lang==='en';
    document.querySelectorAll('.dl li').forEach(function(li){var e=li.dataset.e;if(e<auj){li.remove();return;}
      var j=Math.round((new Date(e)-new Date(auj))/864e5),x=li.querySelector('.dl-j');
      x.textContent=j===0?(en?'Today':'Aujourd’hui'):(en?j+(j>1?' days left':' day left'):'J-'+j);if(j<=7)x.classList.add('urg');});
    document.querySelectorAll('.ev-e[data-e]').forEach(function(x){if(x.dataset.e<auj)x.classList.add('past');});
    var dl=document.querySelector('.dl');if(dl&&!dl.querySelector('li'))dl.remove();})();
  /* agenda : filtres par période, pays, langue, discipline, type et modalité */
  var agf=document.getElementById('agf'),evl=document.getElementById('evl');
  if(agf&&evl){
    var items=[].slice.call(evl.children),n=document.getElementById('agn'),vide=document.getElementById('agv');
    function iso(d){return d.toISOString().slice(0,10)}
    function filtrer(){
      var v={};agf.querySelectorAll('select,input').forEach(function(s){v[s.dataset.f]=s.value});
      var q=(v.q||'').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').trim();
      var now=new Date(),auj=iso(now),k=0;
      items.forEach(function(li){
        var d=li.dataset.d,f=li.dataset.f||d,ok=true,p=v.per;
        if(p==='avenir')ok=!f||f>=auj;
        else if(p==='passe')ok=!!f&&f<auj;
        else if(p&&p!=='tout'){var lim=iso(new Date(now.getTime()+(+p)*864e5));ok=!!d&&f>=auj&&d<=lim;}
        if(ok&&v.p)ok=li.dataset.p===v.p;
        if(ok&&v.r)ok=li.dataset.r===v.r;
        if(ok&&v.s)ok=v.s==='ouvert'?(!!li.dataset.e&&li.dataset.e>=auj):li.dataset.s===v.s;
        if(ok&&q)ok=q.split(/\s+/).every(function(w){return li.dataset.q.normalize('NFD').replace(/[\u0300-\u036f]/g,'').indexOf(w)>-1});
        if(ok&&v.l)ok=(' '+li.dataset.l+' ').indexOf(' '+v.l+' ')>-1;
        if(ok&&v.di)ok=(' '+li.dataset.di+' ').indexOf(' '+v.di+' ')>-1;
        if(ok&&v.t)ok=li.dataset.t===v.t;
        if(ok&&v.m)ok=li.dataset.m===v.m;
        li.hidden=!ok;if(ok)k++;});
      if(n)n.textContent=k+' '+(k>1?n.dataset.pl:n.dataset.un);
      if(vide)vide.hidden=k>0;}
    agf.addEventListener('change',filtrer);agf.addEventListener('input',filtrer);
    agf.addEventListener('submit',function(e){e.preventDefault()});
    agf.addEventListener('reset',function(){setTimeout(filtrer,0)});
    filtrer();}
})();
/* FR / EN : sur les pages qui ont une version dans l'autre langue, le sélecteur y mène directement
   (au lieu de la traduction automatique) ; écouteur en phase de capture, avant celui de site.js */
(function(){
  var alt={};document.querySelectorAll('link[rel=alternate][hreflang]').forEach(function(l){alt[l.getAttribute('hreflang')]=l.getAttribute('href');});
  var sel=document.getElementById('langSel');if(!sel)return;
  var cur=document.documentElement.lang;
  if(cur==='en'){for(var i=0;i<sel.options.length;i++){if(sel.options[i].value==='en')sel.selectedIndex=i;}}
  var bs=document.querySelector('base'),root=new URL(bs?bs.getAttribute('href'):'./',location.href);
  document.addEventListener('change',function(e){
    if(e.target!==sel)return;var v=sel.value;
    if((v==='en'||v==='fr')&&alt[v]&&v!==cur){
      e.stopImmediatePropagation();
      document.cookie='googtrans=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/';
      var path=alt[v].replace('https://ciapphilo.org/','');if(path===''||/\/$/.test(path))path+='index.html';
      location.href=new URL(path,root).href;}
  },true);
})();
