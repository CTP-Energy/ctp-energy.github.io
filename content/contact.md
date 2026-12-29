---
title: "Contact CTP"
url: /contact/
date: 2026-12-20
description: "Contact CTP — CTP Energy. Staff, general info, volunteering, CTP-EOS support, investors, media, privacy, or advertising."
---

<p><img src="/assets/hero/ctp-energy-hero.jpg" alt="CTP Energy" style="max-width:100%;height:auto"></p>

<h2 class="sec">Send a message</h2>
<p>Choose who the message goes to. It is delivered to that person only — addresses are not published, which keeps the bots out.</p>
<form id="contact-form" novalidate>
<label class="cf-label" for="cf-recipient">Send to</label>
<select class="cf-input" id="cf-recipient" name="recipient" required>
<optgroup label="Staff">
<option value="resofactor">Resofactor — Founder</option>
<option value="richard">Richard Crucknol — Investor Documents</option>
</optgroup>
<option value="info">General Info</option>
<option value="volunteer">Volunteer</option>
<option value="ctpeos">CTP-EOS Support</option>
<option value="investors">Investors</option>
<option value="media">Media</option>
<option value="privacy">Privacy</option>
<option value="advertising">Advertising</option>
</select>
<label class="cf-label" for="cf-name">Your name</label>
<input class="cf-input" id="cf-name" name="name" type="text" autocomplete="name" maxlength="120" required />
<label class="cf-label" for="cf-email">Your email</label>
<input class="cf-input" id="cf-email" name="email" type="email" autocomplete="email" maxlength="200" required />
<label class="cf-label" for="cf-subject">Subject</label>
<input class="cf-input" id="cf-subject" name="subject" type="text" maxlength="200" required />
<label class="cf-label" for="cf-message">Message</label>
<textarea class="cf-input" id="cf-message" name="message" rows="8" maxlength="8000" required></textarea>
<div class="cf-hp" aria-hidden="true"><label>Website<input id="cf-website" name="website" type="text" tabindex="-1" autocomplete="off" /></label></div>
<div class="cf-turnstile" data-sitekey="0x4AAAAAAGzHuZKKuM_86jwj" data-theme="auto" style="margin-top:14px"></div>
<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>
<button class="btn cf-submit" type="submit">Send message</button>
<p class="cf-status" id="cf-status" role="status" aria-live="polite"></p>
</form>
<p class="cf-note">Your message and email address go to the person you select, so they can reply. Nothing is published.</p>
<p class="cf-note">General: <a href="mailto:info@ctp-energy.com">info@ctp-energy.com</a> · Investors: <a href="mailto:investors@ctp-energy.com">investors@ctp-energy.com</a> · Media: <a href="mailto:media@ctp-energy.com">media@ctp-energy.com</a> · Advertising: <a href="mailto:advertising@ctp-energy.com">advertising@ctp-energy.com</a></p>
<style>
#contact-form{display:flex;flex-direction:column;gap:6px;max-width:640px}
.cf-label{font-weight:700;color:var(--heading);font-size:16px;margin-top:10px}
.cf-input{background:var(--input-bg);color:var(--text);border:1px solid var(--border-soft);font:inherit;font-size:17px;padding:10px 12px;width:100%;box-sizing:border-box;border-radius:0}
.cf-input:focus{outline:2px solid var(--link);outline-offset:1px;background:var(--input-focus)}
.cf-hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.cf-submit{align-self:flex-start;margin-top:14px;padding:12px 26px;font-size:16px;font-weight:700;cursor:pointer}
.cf-submit[disabled]{opacity:.55;cursor:wait}
.cf-status{font-size:16px;font-weight:700;min-height:1.4em;margin:10px 0 0;overflow-wrap:anywhere}
.cf-note{margin-top:18px;overflow-wrap:anywhere}
</style>
<script>
(function(){
  var started=Date.now();
  var form=document.getElementById('contact-form');
  var status=document.getElementById('cf-status');
  try{
    var to=new URLSearchParams(window.location.search).get('to');
    var allowed={resofactor:1,richard:1,info:1,volunteer:1,ctpeos:1,investors:1,media:1,privacy:1,advertising:1};
    var sel=document.getElementById('cf-recipient');
    if(to&&allowed[to]&&sel.querySelector('option[value="'+to+'"]')){sel.value=to;}
  }catch(e){}
  form.addEventListener('submit',function(ev){
    ev.preventDefault();
    var btn=form.querySelector('.cf-submit');
    var payload={
      recipient:document.getElementById('cf-recipient').value,
      name:document.getElementById('cf-name').value.trim(),
      email:document.getElementById('cf-email').value.trim(),
      subject:document.getElementById('cf-subject').value.trim(),
      message:document.getElementById('cf-message').value.trim(),
      website:document.getElementById('cf-website').value,
      turnstileToken:(document.querySelector('[name="cf-turnstile-response"]')||{}).value||'',
      started:started
    };
    if(!payload.name||!payload.subject||!payload.message||!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(payload.email)){
      status.textContent='Please complete every field with a valid email address.';
      return;
    }
    btn.disabled=true;status.textContent='Sending…';
    fetch('https://ctpidm-contact.ctpenergy.workers.dev/',{
      method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)
    }).then(function(r){return r.json().then(function(j){return{status:r.status,j:j}})})
    .then(function(out){
      btn.disabled=false;
      if(out.j&&out.j.ok){status.textContent='Message sent. Thank you.';form.reset();started=Date.now();}
      else if(out.j&&out.j.error==='not_configured'){status.textContent='Form sending is not live yet — please email info@ctp-energy.com meanwhile.';}
      else if(out.j&&out.j.error==='turnstile'){status.textContent='Bot check did not pass. Please try again.';if(window.turnstile)turnstile.reset();}
      else if(out.j&&out.j.error==='rate_limited'){status.textContent='Too many messages from this connection. Please wait and try again.';}
      else{status.textContent='Message could not be sent. Please email info@ctp-energy.com.';}
    }).catch(function(){
      btn.disabled=false;
      status.textContent='Message could not be sent. Please email info@ctp-energy.com.';
    });
  });
})();
</script>
