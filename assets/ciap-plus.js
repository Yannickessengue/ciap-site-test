/* CIAP — compléments PR 01 : défilement de l'accueil, formulaires, filtre de l'agenda */
(function(){
  var hs=document.querySelector('.hs');
  if(hs){
    var sl=[].slice.call(hs.querySelectorAll('.hs-slide')),dots=[].slice.call(hs.querySelectorAll('.hs-dot')),pb=hs.querySelector('.hs-pause'),i=0,t=null;
    var reduit=window.matchMedia&&window.matchMedia('(prefers-reduced-motion: reduce)').matches,pause=reduit;
    function go(n){i=(n+sl.length)%sl.length;sl.forEach(function(s,k){s.classList.toggle('on',k===i);s.setAttribute('aria-hidden',k!==i)});dots.forEach(function(d,k){d.classList.toggle('on',k===i)});hs.classList.toggle('s2',i===1);hs.classList.toggle('s3',i===2);}
    function run(){clearInterval(t);if(!pause)t=setInterval(function(){go(i+1)},10000);}
    dots.forEach(function(d,k){d.addEventListener('click',function(){go(k);run()})});
    if(pb){pb.addEventListener('click',function(){pause=!pause;pb.textContent=pause?'▶':'❚❚';pb.setAttribute('aria-label',pause?'Relancer le défilement':'Mettre en pause le défilement');run()});if(reduit)pb.textContent='▶';}
    hs.addEventListener('mouseenter',function(){clearInterval(t)});hs.addEventListener('mouseleave',run);
    hs.addEventListener('focusin',function(){clearInterval(t)});
    go(0);run();
  }
  document.querySelectorAll('form[data-dif]').forEach(function(f){f.addEventListener('submit',function(e){
    e.preventDefault();var ok=f.querySelector('.dif-ok');ok.hidden=false;});});
  var pf=document.getElementById('pf');
  if(pf)pf.addEventListener('submit',function(e){e.preventDefault();var d=new FormData(pf),b='Annonce proposée via ciapphilo.org\n\n';
    pf.querySelectorAll('label').forEach(function(l){var x=l.querySelector('input,select,textarea');if(x&&x.name)b+=l.firstChild.textContent.replace('*','').trim()+' : '+(d.get(x.name)||'')+'\n';});
    location.href='mailto:contact@ciapphilo.org?subject='+encodeURIComponent('African Philosophy Diffusion — '+d.get('titre'))+'&body='+encodeURIComponent(b);});
  var evf=document.getElementById('evf');
  if(evf)evf.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var v=b.dataset.t;
    evf.querySelectorAll('button').forEach(function(x){x.classList.toggle('on',x===b)});
    document.querySelectorAll('#evl li').forEach(function(li){li.hidden=!(v==='all'||li.dataset.t===v)});});
})();
/* FR / EN : sur les pages qui ont une version dans l'autre langue, le sélecteur y mène directement
   (au lieu de la traduction automatique) ; écouteur en phase de capture, avant celui de site.js */
(function(){
  var alt={};document.querySelectorAll('link[rel=alternate][hreflang]').forEach(function(l){alt[l.getAttribute('hreflang')]=l.getAttribute('href');});
  var sel=document.getElementById('langSel');if(!sel)return;
  var cur=document.documentElement.lang;
  if(cur==='en'){for(var i=0;i<sel.options.length;i++){if(sel.options[i].value==='en')sel.selectedIndex=i;}}
  var root=new URL(document.querySelector('base')?'../':'./',location.href);
  document.addEventListener('change',function(e){
    if(e.target!==sel)return;var v=sel.value;
    if((v==='en'||v==='fr')&&alt[v]&&v!==cur){
      e.stopImmediatePropagation();
      document.cookie='googtrans=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/';
      var path=alt[v].replace('https://ciapphilo.org/','');if(path===''||/\/$/.test(path))path+='index.html';
      location.href=new URL(path,root).href;}
  },true);
})();
