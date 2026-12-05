/* CIAP — scripts communs de la refonte (légers, sans dépendance) */
(function(){
  var legacy=document.body.classList.contains('legacy');
  var hd=document.getElementById('hd'),bg=document.getElementById('bg'),menu=document.getElementById('menu');
  if(bg&&menu){
    var toggle=function(){var o=menu.classList.toggle('open');hd.classList.toggle('ouvert',o);bg.setAttribute('aria-expanded',o)};
    if(!legacy){bg.addEventListener('click',toggle);}
    else{ /* site.js (contenus existants) bascule déjà #menu.open : on synchronise seulement */
      bg.addEventListener('click',function(){setTimeout(function(){var o=menu.classList.contains('open');hd.classList.toggle('ouvert',o);bg.setAttribute('aria-expanded',o)},0)});}
  }
  /* African Philosophy Diffusion : formulaire d'inscription (préversion, gestionnaire de liste à brancher) */
  document.querySelectorAll('form[data-dif]').forEach(function(f){
    f.addEventListener('submit',function(e){
      var action=f.getAttribute('data-action');
      if(action){f.action=action;return;}   /* URL du gestionnaire de liste, une fois choisi */
      e.preventDefault();f.querySelector('.dif-ok').hidden=false;});
  });
  /* Proposer une annonce : courriel structuré en attendant la file de modération en ligne */
  var pf=document.getElementById('pf');
  if(pf)pf.addEventListener('submit',function(e){e.preventDefault();var d=new FormData(pf),b='Annonce proposée via ciapphilo.org\n\n';
    pf.querySelectorAll('label').forEach(function(l){var i=l.querySelector('input,select,textarea');if(i&&i.name){b+=l.firstChild.textContent.replace('*','').trim()+' : '+(d.get(i.name)||'')+'\n';}});
    location.href='mailto:contact@ciapphilo.org?subject='+encodeURIComponent('African Philosophy Diffusion — '+d.get('titre'))+'&body='+encodeURIComponent(b);});
  /* filtre de l'agenda */
  var evf=document.getElementById('evf');
  if(evf)evf.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var t=b.dataset.t;
    evf.querySelectorAll('button').forEach(function(x){x.classList.toggle('on',x===b)});
    document.querySelectorAll('#evl li').forEach(function(li){li.hidden=!(t==='all'||li.dataset.t===t)});});
  /* variantes de fond de la grande section d'accueil (préversion) */
  var hero=document.getElementById('hero');
  if(hero){var pv=document.createElement('div');pv.className='pv';pv.setAttribute('role','group');pv.setAttribute('aria-label','Variante de fond');
    pv.innerHTML='<button type="button" data-v="gris" aria-pressed="true">Fond gris</button><button type="button" data-v="clair" aria-pressed="false">Fond clair</button>';
    hero.appendChild(pv);
    var set=function(v){hero.classList.toggle('clair',v==='clair');pv.querySelectorAll('button').forEach(function(b){b.setAttribute('aria-pressed',b.dataset.v===v)})};
    pv.addEventListener('click',function(e){var b=e.target.closest('button');if(b)set(b.dataset.v)});
    if(/[?&]fond=clair/.test(location.search))set('clair');}
  /* recherche interne */
  var q=document.getElementById('q');
  if(q){var idx=null,res=document.getElementById('res');
    var norm=function(s){return (s||'').normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase()};
    var esc=function(s){return s.replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})};
    var run=function(){var v=norm(q.value).trim();if(!idx||v.length<2){res.innerHTML='';return;}var ws=v.split(/\s+/);
      var hits=idx.map(function(p){var h=norm(p.t+' '+p.d+' '+p.x),s=0;ws.forEach(function(w){if(h.indexOf(w)>-1)s+=1+(norm(p.t).indexOf(w)>-1?2:0)});return{p:p,s:s}})
        .filter(function(x){return x.s>=ws.length}).sort(function(a,b){return b.s-a.s}).slice(0,20);
      res.innerHTML=hits.length?hits.map(function(x){return '<li><a href="'+x.p.u+'">'+esc(x.p.t)+'</a><p>'+esc(x.p.d)+'</p></li>'}).join(''):'<li>Aucun résultat.</li>';};
    fetch('assets/recherche.json').then(function(r){return r.json()}).then(function(j){idx=j;var m=location.search.match(/[?&]q=([^&]+)/);if(m)q.value=decodeURIComponent(m[1]);run();});
    q.addEventListener('input',run);}
  /* traduction automatique (autres langues) — uniquement hors pages existantes, site.js s'en charge sinon */
  if(!legacy){
    window.gtInit=function(){new google.translate.TranslateElement({pageLanguage:'fr',includedLanguages:'fr,en,pt,ar,sw,es,de',autoDisplay:false},'gt');};
    var sel=document.getElementById('langSel');
    if(sel){var m=document.cookie.match(/googtrans=\/fr\/(\w+)/);if(m)sel.value=m[1];
      var apply=function(l){var c=document.querySelector('#gt select.goog-te-combo');if(!c){setTimeout(function(){apply(l)},300);return;}
        if(l==='fr'){document.cookie='googtrans=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/';document.cookie='googtrans=;expires=Thu, 01 Jan 1970 00:00:00 GMT;path=/;domain='+location.hostname;location.reload();return;}
        c.value=l;c.dispatchEvent(new Event('change'));document.documentElement.dir=(l==='ar')?'rtl':'ltr';};
      sel.addEventListener('change',function(){apply(this.value)});}
  }
})();
