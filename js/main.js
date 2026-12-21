(function(){
  "use strict";

  /* ---------- Theme: all 57 CTPVerse themes ---------- */
  var themeSelect = document.getElementById('themeSelect');
  var THEME_KEY = 'ctp-energy-theme';
  function applyTheme(){
    document.documentElement.setAttribute('data-theme', themeSelect.value);
    try{ localStorage.setItem(THEME_KEY, themeSelect.value); }catch(e){}
  }
  var currentTheme = document.documentElement.getAttribute('data-theme');
  if(currentTheme){
    for(var i=0;i<themeSelect.options.length;i++){
      if(themeSelect.options[i].value===currentTheme){ themeSelect.value=currentTheme; break; }
    }
  }
  themeSelect.addEventListener('change', applyTheme);
  themeSelect.addEventListener('input', applyTheme);

  /* ---------- Width: Nuke / Full toggle button, left of the theme picker —
     the head bootstrap already applied the width (?width= param, then the
     shared ctp-width key), so this only syncs the button and toggles. ---------- */
  var widthBtn = document.getElementById('widthToggle');
  function syncWidthBtn(){
    var isFull = document.documentElement.getAttribute('data-width') === 'full';
    widthBtn.textContent = isFull ? 'WIDTH: Full' : 'WIDTH: Nuke';
    widthBtn.setAttribute('aria-pressed', isFull ? 'true' : 'false');
  }
  syncWidthBtn();
  widthBtn.addEventListener('click', function(){
    var current = document.documentElement.getAttribute('data-width') || 'nuke';
    var next = current === 'full' ? 'nuke' : 'full';
    document.documentElement.setAttribute('data-width', next);
    try{ localStorage.setItem('ctp-width', next); }catch(e){}
    syncWidthBtn();
  });

  /* ---------- Hero rotator ----------
     3 standing hero slides, then every Articles-tab article (newest first)
     from /assets/hero/articles.json — first image cover-cropped into the
     same 16:9 viewport, Orbitron title link in the caption bar, whole
     slide links to the article. Article images load lazily: only the
     current + next slide get a src, so 240 slides cost no extra page load. */
  var vp=document.getElementById('heroViewport');
  if(vp){
    var slides=Array.prototype.slice.call(vp.querySelectorAll('.hero-slide')), cap=document.getElementById('heroCaption'), cnt=document.getElementById('heroCount'), cur=0, timer=null, swipeAt=0;
    function load(i){
      var s=slides[(i+slides.length)%slides.length]; if(!s)return;
      var img=s.querySelector('img[data-src]');
      if(img){img.src=img.getAttribute('data-src');img.removeAttribute('data-src');}
    }
    function caption(){
      if(!cap)return;
      cap.textContent=slides[cur].getAttribute('data-caption')||'';
      var href=slides[cur].getAttribute('data-href');
      if(href){cap.setAttribute('href',href);}else{cap.removeAttribute('href');}
    }
    function show(n){
      var prev=slides[cur]; cur=(n+slides.length)%slides.length;
      load(cur); load(cur+1);
      prev.classList.remove('is-active'); prev.classList.add('is-leaving');
      slides[cur].classList.add('is-active');
      setTimeout(function(){prev.classList.remove('is-leaving');},1100);
      caption();
      if(cnt)cnt.textContent=(cur+1)+' / '+slides.length;
    }
    function auto(){timer=setInterval(function(){show(cur+1);},6000);}
    function reset(){clearInterval(timer);auto();}
    var p=document.getElementById('heroPrev'),x=document.getElementById('heroNext');
    if(p)p.addEventListener('click',function(){show(cur-1);reset();});
    if(x)x.addEventListener('click',function(){show(cur+1);reset();});
    var sx=null;
    vp.addEventListener('touchstart',function(e){sx=e.touches[0].clientX;},{passive:true});
    vp.addEventListener('touchend',function(e){if(sx===null)return;var d=e.changedTouches[0].clientX-sx;if(Math.abs(d)>40){swipeAt=Date.now();show(cur+(d<0?1:-1));reset();}sx=null;},{passive:true});
    /* A swipe must not fall through as a tap on the article link. */
    vp.addEventListener('click',function(e){if(Date.now()-swipeAt<500){e.preventDefault();e.stopPropagation();}},true);
    caption();
    auto();
    fetch('/assets/hero/articles.json').then(function(r){return r.json();}).then(function(list){
      var arrow=vp.querySelector('.hero-arrow');
      list.forEach(function(a){
        var fig=document.createElement('figure');
        fig.className='hero-slide';
        fig.setAttribute('data-caption',a.title);
        fig.setAttribute('data-href',a.url);
        var link=document.createElement('a');
        link.className='hero-link'; link.href=a.url; link.setAttribute('aria-label',a.title);
        var img=document.createElement('img');
        img.setAttribute('data-src',a.img); img.alt=a.title;
        img.loading='lazy'; img.decoding='async'; img.width=1920; img.height=1080;
        link.appendChild(img); fig.appendChild(link);
        vp.insertBefore(fig,arrow);
        slides.push(fig);
      });
      /* THE CTP LINEAGE hero for Drazen, staggered mid-rotator (slide 90),
         far from both Great Pyramid heroes (slides 2 and last). */
      var lfig=document.createElement('figure');
      lfig.className='hero-slide';
      lfig.setAttribute('data-caption','THE CTP LINEAGE \u2014 Tesla predicted. Drazen discovered. Resofactor continues.');
      lfig.setAttribute('data-href','/articles/2026-09-09-the-unsung-successor-to-nikola-tesla/');
      var llink=document.createElement('a');
      llink.className='hero-link'; llink.href='/articles/2026-09-09-the-unsung-successor-to-nikola-tesla/';
      llink.setAttribute('aria-label','THE CTP LINEAGE \u2014 The Unsung Successor to Nikola Tesla');
      var limg=document.createElement('img');
      limg.setAttribute('data-src','/assets/hero/hero-ctp-lineage.jpg');
      limg.alt='THE CTP LINEAGE \u2014 Nikola Tesla and Drazen Premate';
      limg.loading='lazy'; limg.decoding='async'; limg.width=1920; limg.height=1080;
      llink.appendChild(limg); lfig.appendChild(llink);
      vp.insertBefore(lfig,arrow);
      slides.splice(89,0,lfig);
      /* Great Pyramid hero B, staggered at the very end of the rotator,
         far from hero A (slide 2): links to the project corporate site. */
      var gfig=document.createElement('figure');
      gfig.className='hero-slide';
      gfig.setAttribute('data-caption','CTP: The Great Pyramid Project & Campus\u2122 \u2014 Visit the project website');
      gfig.setAttribute('data-href','https://ctp-tgp.github.io/');
      var glink=document.createElement('a');
      glink.className='hero-link'; glink.href='https://ctp-tgp.github.io/';
      glink.setAttribute('aria-label','CTP: The Great Pyramid Project and Campus \u2014 visit the project website');
      var gimg=document.createElement('img');
      gimg.setAttribute('data-src','/assets/hero/hero-great-pyramid-site.jpg');
      gimg.alt='CTP: The Great Pyramid Project and Campus \u2014 night view with twin beams';
      gimg.loading='lazy'; gimg.decoding='async'; gimg.width=1920; gimg.height=1080;
      glink.appendChild(gimg); gfig.appendChild(glink);
      vp.insertBefore(gfig,arrow);
      slides.push(gfig);
      load(cur+1);
      if(cnt)cnt.textContent=(cur+1)+' / '+slides.length;
    }).catch(function(){});
  }
  /* ---------- CTPVerse site rotator (bottom left) ---------- */
  var rot=document.getElementById('siteRotator');
  if(rot){
    var sites=[["CTPVerse","https://ctpverse.github.io/"],["Club CTP","https://club-ctp.github.io/"],["CTP Magazine","https://ctp-magazine.github.io/"],["CTP Space Systems","https://ctp-space-systems.github.io/"],["CTP-EOS","https://ctp-eos.github.io/"],["CTPETEAMS","https://ctpeteams.github.io/"],["CTPENN","https://ctpenn.github.io/"],["CTP Music","https://ctp-music.github.io/"],["CTP-PSY","https://ctp-psy.github.io/"],["CTP University","https://ctp-university.github.io/"]];
    var ri=0,rc=document.getElementById('siteRotCount'),rt=null;
    function rshow(n){ri=(n+sites.length)%sites.length;rot.textContent=sites[ri][0];rot.href=sites[ri][1];if(rc)rc.textContent=(ri+1)+' / '+sites.length;}
    function rauto(){rt=setInterval(function(){rshow(ri+1);},4000);}
    function rreset(){clearInterval(rt);rauto();}
    var rp=document.getElementById('siteRotPrev'),rx=document.getElementById('siteRotNext');
    if(rp)rp.addEventListener('click',function(){rshow(ri-1);rreset();});
    if(rx)rx.addEventListener('click',function(){rshow(ri+1);rreset();});
    rauto();
  }

  /* ---------- CTP Magazine Traffic Stats above Press Room ---------- */
  document.querySelectorAll('a[href="https://ctp-magazine.github.io/site-traffic/"],a[href="/ctp-is-disclosure/#magazine-linkedin-reporting"]').forEach(function(x){x.href='/ctp-magazine-traffic-stats/';});
  if(!document.querySelector('a[href="/ctp-magazine-traffic-stats/"]')){
    document.querySelectorAll('a[href="/press-room/"]').forEach(function(pr){
      var a=document.createElement('a');
      a.href='/ctp-magazine-traffic-stats/';
      a.textContent='CTP Magazine Traffic Stats';
      if(pr.parentElement && pr.parentElement.tagName==='LI'){
        var li=document.createElement('li'); li.appendChild(a);
        pr.parentElement.parentElement.insertBefore(li,pr.parentElement);
      }
    });
  }

  /* ---------- Business Units on the right side ---------- */
  (function(){
    var bu=document.querySelector('section[aria-label="Business units"]');
    var right=document.querySelector('.col-right');
    if(bu && right && !right.contains(bu)){ right.appendChild(bu); }
  })();

  /* ---------- CTP Ads skyscrapers under Main Menu (CTP-EOS + FIN-DSP only) ---------- */
  (function(){
    if(document.getElementById('ctp-ads')) return;
    var left=document.querySelector('.col-left');
    var menu=left && left.querySelector('section[aria-label="Main menu"]');
    if(!menu) return;
    var ads=[
    ['https://ctp-eos.github.io/sponsors/','CTP-EOS — Become a corporate sponsor','/assets/branding/ctp-eos-sponsors-skyscraper-154.jpg','/assets/branding/ctp-eos-sponsors-skyscraper.jpg','CTP-EOS — The Disclosure Linux. Become a corporate sponsor.'],
    ['https://github.com/ctp-eos','CTP-EOS — The Disclosure Linux','/assets/branding/ctp-eos-skyscraper-154.jpg','/assets/branding/ctp-eos-skyscraper.jpg','CTP-EOS — The Disclosure Linux. The extraterrestrial operating system from C-domain.'],
    ['https://ctp-eos.github.io/sponsors/','CTP-EOS — Become a corporate sponsor','/assets/branding/ctp-eos-sponsors-skyscraper-nh-154.jpg','/assets/branding/ctp-eos-sponsors-skyscraper-nh.jpg','CTP-EOS — The Disclosure Linux. The non-human operating system from C-domain. Become a corporate sponsor.'],
    ['https://github.com/ctp-eos','CTP-EOS — The Disclosure Linux','/assets/branding/ctp-eos-skyscraper-nh-154.jpg','/assets/branding/ctp-eos-skyscraper-nh.jpg','CTP-EOS — The Disclosure Linux. The non-human operating system from C-domain.'],
    ['https://ctp-eos.github.io/sponsors/','CTP-EOS — Become a corporate sponsor','/assets/branding/ctp-eos-sponsors-skyscraper-hc-154.jpg','/assets/branding/ctp-eos-sponsors-skyscraper-hc.jpg','CTP-EOS — The Disclosure Linux. The higher-consciousness operating system from C-domain. Become a corporate sponsor.'],
    ['https://github.com/ctp-eos','CTP-EOS — The Disclosure Linux','/assets/branding/ctp-eos-skyscraper-hc-154.jpg','/assets/branding/ctp-eos-skyscraper-hc.jpg','CTP-EOS — The Disclosure Linux. The higher-consciousness operating system from C-domain.'],
    ['https://www.patreon.com/findsp','FIN-DSP on Patreon','/assets/sponsored-ads/findsp-patreon-skyscraper-154.jpg','/assets/sponsored-ads/findsp-patreon-skyscraper.jpg','FIN-DSP on Patreon — Support the music development community']
    ];
    var sec=document.createElement('section');
    sec.className='block'; sec.id='ctp-ads'; sec.setAttribute('aria-label','CTP Ads');
    var html='<div class="block-title" style="font-family:Tahoma,Verdana,sans-serif;font-size:12px;letter-spacing:.07em;">CTP Ads</div>'
      +'<div class="block-body" style="padding:0">'
      +'<style>.sky-rot{position:relative;width:100%;aspect-ratio:154/638;overflow:hidden}'
      +'.sky-rot a{position:absolute;inset:0;display:block;line-height:0;opacity:0;pointer-events:none;transition:opacity 1.5s ease}'
      +'.sky-rot a.on{opacity:1;pointer-events:auto}.sky-rot img{display:block;width:100%;height:auto}</style>'
      +'<div class="sky-rot">';
    ads.forEach(function(ad){
      html+='<a href="'+ad[0]+'" target="_blank" rel="noopener noreferrer" aria-label="'+ad[1]+'">'
        +'<picture><source media="(max-width: 800px)" data-srcset="'+ad[2]+'" />'
        +'<img data-src="'+ad[3]+'" alt="'+ad[4]+'" width="154" height="638" /></picture></a>';
    });
    html+='</div></div>';
    sec.innerHTML=html;
    menu.parentNode.insertBefore(sec, menu.nextSibling);
    var rot=sec.querySelector('.sky-rot'), items=rot.querySelectorAll('a');
    function hydrate(a){
      var s=a.querySelector('source');
      if(s && s.hasAttribute('data-srcset')){ s.setAttribute('srcset',s.getAttribute('data-srcset')); s.removeAttribute('data-srcset'); }
      var img=a.querySelector('img');
      if(img && img.hasAttribute('data-src')){ img.setAttribute('src',img.getAttribute('data-src')); img.removeAttribute('data-src'); }
    }
    var cur=Math.floor(Math.random()*items.length);
    hydrate(items[cur]); items[cur].classList.add('on');
    var timer=null, visible=false;
    function start(){ if(timer) return;
      timer=setInterval(function(){ var next;
        do{ next=Math.floor(Math.random()*items.length); }while(next===cur);
        hydrate(items[next]); items[cur].classList.remove('on');
        items[next].classList.add('on'); cur=next; },6000); }
    function stop(){ if(timer){ clearInterval(timer); timer=null; } }
    function sync(){ if(visible && !document.hidden){ start(); } else { stop(); } }
    document.addEventListener('visibilitychange',sync);
    if(window.IntersectionObserver){
      new IntersectionObserver(function(e){ visible=!!(e[0] && e[0].isIntersecting); sync(); },
        { rootMargin:'400px' }).observe(rot);
    } else { visible=true; }
    sync();
  })();
})();
