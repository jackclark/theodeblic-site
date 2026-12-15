# Turns the Claude Design page (Main.dc.html) into the plain website files.
# Usage: python3 -I tools/build_static.py <Main.dc.html> <assets_dir> <out_dir> <fonts_dir>
# Example (from the repo root): python3 -I tools/build_static.py Main.dc.html assets /tmp/out fonts
# Then copy /tmp/out/index.html (and any new files in /tmp/out/assets) into the repo.
import re, os, shutil, sys
SRC = sys.argv[1]; ASSETS = sys.argv[2]; OUT = sys.argv[3]
s = open(SRC, encoding='utf8').read()
helmet = re.search(r'<helmet>(.*?)</helmet>', s, re.S).group(1)
body = s[s.index('</helmet>') + len('</helmet>'): s.index('</x-dc>')]

ACCENT = '#5AA2FF'
# root wrapper
a = '<div class="{{rootClass}}" style="--accent: {{accent}};'
assert body.count(a) == 1
body = body.replace(a, '<div id="site" class="lang-en" style="--accent: %s;' % ACCENT)

# language buttons
body = re.sub(r'<button type="button" onClick="\{\{setEn\}\}" aria-pressed="\{\{isEn\}\}" style="([^"]*)">EN</button>',
  lambda m: '<button type="button" id="btn-en" aria-pressed="true" style="%s">EN</button>' % re.sub(r'\{\{enLine\}\}', ACCENT, re.sub(r'\{\{enColor\}\}', '#EAF0FF', m.group(1))), body)
body = re.sub(r'<button type="button" onClick="\{\{setFr\}\}" aria-pressed="\{\{isFr\}\}" style="([^"]*)">FR</button>',
  lambda m: '<button type="button" id="btn-fr" aria-pressed="false" style="%s">FR</button>' % re.sub(r'\{\{frLine\}\}', 'transparent', re.sub(r'\{\{frColor\}\}', '#9FB0D6', m.group(1))), body)
body = body.replace('onClick="{{showMain}}"', 'data-nav="main"')
# views (Coaching, Record, Gallery): the menu link gets data-navlink so it can be highlighted
for page, fn, col in (('coaching', 'showCoaching', 'coachColor'), ('record', 'showRecord', 'recColor'), ('gallery', 'showGallery', 'galColor')):
    a = 'onClick="{{%s}}" style="min-height: 44px; display: flex; align-items: center; color: {{%s}}"' % (fn, col)
    assert body.count(a) == 1, page
    body = body.replace(a, 'data-nav="%s" data-navlink="%s" style="min-height: 44px; display: flex; align-items: center"' % (page, page))
    body = body.replace('onClick="{{%s}}"' % fn, 'data-nav="%s"' % page)
# links into a spot on the Coaching view (#learn-rise, #private-coaching)
body = body.replace('onClick="{{showCoachingAt}}"', 'data-nav="coaching-at"')
EN = ['Sponsorship', 'Press and media', 'Clinic or workshop', 'Event appearance', 'Something else']
FR = ['Partenariat', 'Presse et médias', 'Stage ou atelier', 'Apparition à un événement', 'Autre']
for i in range(5):
    a = '<option>{{o%d}}</option>' % (i + 1); assert body.count(a) == 1
    body = body.replace(a, '<option data-en="%s" data-fr="%s">%s</option>' % (EN[i], FR[i], EN[i]))
assert '{{' not in body and '{{' not in helmet, re.findall(r'\{\{[^}]*\}\}', body + helmet)

# fonts: replace Google Fonts links with local files
helmet = re.sub(r'<link rel="preconnect"[^>]*>\s*', '', helmet)
helmet = re.sub(r'<link href="https://fonts.googleapis.com[^>]*>\s*', '', helmet)
assert 'googleapis' not in helmet and 'gstatic' not in helmet
FONTCSS = (
 "@font-face{font-family:'Inter';font-weight:400;font-style:normal;font-display:swap;src:url(fonts/inter-latin-400-normal.woff2) format('woff2')}"
 "@font-face{font-family:'Inter';font-weight:500;font-style:normal;font-display:swap;src:url(fonts/inter-latin-500-normal.woff2) format('woff2')}"
 "@font-face{font-family:'Space Grotesk';font-weight:500;font-style:normal;font-display:swap;src:url(fonts/space-grotesk-latin-500-normal.woff2) format('woff2')}"
 "@font-face{font-family:'Space Grotesk';font-weight:700;font-style:normal;font-display:swap;src:url(fonts/space-grotesk-latin-700-normal.woff2) format('woff2')}")
os.makedirs(OUT + '/fonts', exist_ok=True)
# Fonts: pass a flat folder of the four .woff2 files as the 4th argument (the repo's fonts/ folder works).
FONTS = sys.argv[4] if len(sys.argv) > 4 else None
FD = os.path.dirname(os.path.abspath(__file__)) + '/fonts-npm/node_modules/@fontsource/'
for fam, names in (('inter', ['inter-latin-400-normal.woff2','inter-latin-500-normal.woff2']), ('space-grotesk', ['space-grotesk-latin-500-normal.woff2','space-grotesk-latin-700-normal.woff2'])):
    for n in names: shutil.copy((FONTS + '/' + n) if FONTS else (FD + fam + '/files/' + n), OUT + '/fonts/' + n)
# assets
ids = sorted(set(re.findall(r'/_blob/([0-9a-f]{32})', body + helmet)))
files = {}
for f in os.listdir(ASSETS):
    files[f.split('.')[0]] = f
os.makedirs(OUT + '/assets', exist_ok=True)
for i in ids:
    shutil.copy(os.path.join(ASSETS, files[i]), OUT + '/assets/' + files[i])
body = re.sub(r'/_blob/([0-9a-f]{32})', lambda m: 'assets/' + files[m.group(1)], body)
helmet = re.sub(r'/_blob/([0-9a-f]{32})', lambda m: 'assets/' + files[m.group(1)], helmet)

poster = [files[i] for i in ids if files[i].endswith('.jpg')]
desc = 'Théo de Blic, professional acro paragliding pilot. Nine-time Acro World Tour champion and two-time Acro World Champion. Achievements, sponsorship and contact.'
js = r'''
(function () {
  var site = document.getElementById('site');
  var accent = getComputedStyle(site).getPropertyValue('--accent').trim() || '#5AA2FF';
  var bEn = document.getElementById('btn-en'), bFr = document.getElementById('btn-fr');
  function setLang(l, save) {
    var fr = l === 'fr';
    site.classList.remove('lang-fr', 'lang-en'); site.classList.add(fr ? 'lang-fr' : 'lang-en');
    document.documentElement.lang = fr ? 'fr' : 'en';
    bEn.setAttribute('aria-pressed', String(!fr)); bFr.setAttribute('aria-pressed', String(fr));
    bEn.style.color = fr ? '#9FB0D6' : '#EAF0FF'; bFr.style.color = fr ? '#EAF0FF' : '#9FB0D6';
    bEn.style.borderBottomColor = fr ? 'transparent' : accent; bFr.style.borderBottomColor = fr ? accent : 'transparent';
    Array.prototype.forEach.call(document.querySelectorAll('option[data-en]'), function (o) { o.textContent = o.getAttribute(fr ? 'data-fr' : 'data-en'); });
    if (save) { try { localStorage.setItem('lang', l); } catch (e) {} }
  }
  bEn.addEventListener('click', function () { setLang('en', true); });
  bFr.addEventListener('click', function () { setLang('fr', true); });
  var VIEWS = ['coaching', 'record', 'gallery'];
  function setPage(p) {
    VIEWS.forEach(function (v) { site.classList.toggle('page-' + v, p === v); });
    Array.prototype.forEach.call(document.querySelectorAll('[data-navlink]'), function (l) { l.style.color = l.getAttribute('data-navlink') === p ? accent : 'inherit'; });
  }
  Array.prototype.forEach.call(document.querySelectorAll('[data-nav]'), function (a) {
    a.addEventListener('click', function (e) {
      e.preventDefault();
      var v = a.getAttribute('data-nav');
      var view = VIEWS.indexOf(v) >= 0;
      var h = view ? '#' + v : (a.getAttribute('href') || '#top');
      setPage(view ? v : (v === 'coaching-at' ? 'coaching' : 'main'));
      try { history.replaceState(null, '', h); } catch (x) {}
      setTimeout(function () {
        try {
          if (view) window.scrollTo({ top: 0, behavior: 'smooth' });
          else { var el = document.querySelector(h); if (el) el.scrollIntoView({ behavior: 'smooth' }); }
        } catch (x) {}
      }, view ? 30 : 60);
    });
  });
  var h0 = location.hash;
  if (h0 === '#learn-rise' || h0 === '#private-coaching') setPage('coaching');
  else if (VIEWS.indexOf(h0.slice(1)) >= 0) setPage(h0.slice(1));
  try {
    var hdr = document.querySelector('header'), ly = window.scrollY || 0, tk = false;
    var upd = function () {
      tk = false;
      var y = window.scrollY || 0, d = y - ly;
      var phone = window.matchMedia && matchMedia('(max-width:760px)').matches;
      var bottom = y + window.innerHeight >= document.documentElement.scrollHeight - 2;
      if (!phone || y < 80) { hdr.classList.remove('hdr-hide'); ly = y; }
      else if (d > 6) { hdr.classList.add('hdr-hide'); ly = y; }
      else if (d < -6 && !bottom) { hdr.classList.remove('hdr-hide'); ly = y; }
      else if (Math.abs(d) > 6) ly = y;
    };
    window.addEventListener('scroll', function () { if (!tk) { tk = true; requestAnimationFrame(upd); } }, { passive: true });
    document.addEventListener('focusin', function (e) { try { if (hdr.contains(e.target) && e.target.matches(':focus-visible')) hdr.classList.remove('hdr-hide'); } catch (x) {} });
  } catch (e) {}
  try { var T0 = Date.now(); var M = { en: { sending: 'Sending…', ok: 'Thank you, your message has been sent. Théo will get back to you soon.', err: 'Sorry, that did not send. Please try again in a moment.', prev: 'This is a preview: messages are only sent from the live website.' }, fr: { sending: 'Envoi en cours…', ok: 'Merci, votre message a bien été envoyé. Théo vous répondra bientôt.', err: "Désolé, l'envoi a échoué. Veuillez réessayer dans un instant.", prev: "Ceci est un aperçu : les messages ne sont envoyés que depuis le site en ligne." } }; document.addEventListener('submit', (e) => { var f = e.target; if (!f || !f.hasAttribute || !f.hasAttribute('data-form')) return; e.preventDefault(); var fr = !!document.querySelector('.lang-fr'); var m = M[fr ? 'fr' : 'en']; var st = f.querySelector('.form-status'); var say = (t, bad) => { if (st) { st.textContent = t; st.style.color = bad ? '#FF9B9B' : '#C4D0EE'; } }; if (!/theodeblic\.fr$/.test(location.hostname)) { say(m.prev); return; } var btn = f.querySelector('button[type=submit]'); var fd = new FormData(f); fd.append('form', f.getAttribute('data-form')); fd.append('lang', fr ? 'fr' : 'en'); fd.append('t', String(Date.now() - T0)); if (btn) btn.disabled = true; say(m.sending); fetch('/send.php', { method: 'POST', body: fd }).then((r) => r.json()).then((j) => { if (j && j.ok) { say(m.ok); f.reset(); } else { say(m.err, true); } }).catch(() => say(m.err, true)).then(() => { if (btn) btn.disabled = false; }); }, true); } catch (e) {}
  var start = null;
  try { start = localStorage.getItem('lang'); } catch (e) {}
  if (!start) start = ((navigator.language || '').toLowerCase().indexOf('fr') === 0) ? 'fr' : 'en';
  if (start === 'fr') setLang('fr', false);
  try {
    if (window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    if (!('IntersectionObserver' in window)) return;
    var els = Array.prototype.slice.call(document.querySelectorAll('[data-count], #top div[style*="font-size: 56px"], #achievements div[style*="font-size: 56px"]')).filter(function (el, i, a) { return a.indexOf(el) === i && /^\d+$/.test((el.getAttribute('data-count') || el.textContent || '').trim()); });
    var run = function (el) { var to = +(el.getAttribute('data-count') || el.textContent.trim()); var from = el.hasAttribute('data-from') ? +el.getAttribute('data-from') : (to > 1900 ? to - 20 : 0); var d = 1800; var t0 = performance.now(); var step = function (t) { var k = Math.min(1, (t - t0) / d); var e = 1 - Math.pow(1 - k, 3); el.textContent = String(Math.round(from + (to - from) * e)); if (k < 1) requestAnimationFrame(step); else el.textContent = String(to); }; requestAnimationFrame(step); };
    var io = new IntersectionObserver(function (entries) { entries.forEach(function (en) { if (en.isIntersecting) { io.unobserve(en.target); run(en.target); } }); }, { threshold: 0.5 });
    els.forEach(function (el) { io.observe(el); });
  } catch (e) {}
})();
'''

# Structured data: tells search engines and AI assistants who the page is about and
# which other profiles are his (sameAs). Keep the facts in step with the page text.
import json as _json
LD = _json.dumps({
    "@context": "https://schema.org",
    "@graph": [
        {"@type": "WebSite", "@id": "https://theodeblic.fr/#website", "url": "https://theodeblic.fr/",
         "name": "Théo de Blic", "inLanguage": ["en", "fr"], "about": {"@id": "https://theodeblic.fr/#theo"}},
        {"@type": "ProfilePage", "@id": "https://theodeblic.fr/#page", "url": "https://theodeblic.fr/",
         "name": "Théo de Blic — Acro paragliding pilot", "isPartOf": {"@id": "https://theodeblic.fr/#website"},
         "mainEntity": {"@id": "https://theodeblic.fr/#theo"}},
        {"@type": "Person", "@id": "https://theodeblic.fr/#theo", "name": "Théo de Blic",
         "url": "https://theodeblic.fr/", "image": "https://theodeblic.fr/og-image.jpg",
         "description": desc, "jobTitle": "Professional acro paragliding pilot",
         "nationality": {"@type": "Country", "name": "France"},
         "knowsAbout": ["Acro paragliding", "Paragliding", "SIV training"],
         "award": ["Acro World Tour champion (nine times)", "Acro World Champion (twice)"],
         "affiliation": {"@type": "Organization", "name": "Rise Paragliding", "url": "https://riseparagliding.com"},
         "sponsor": {"@type": "Organization", "name": "NOVA Paragliders", "url": "https://www.nova.eu"},
         "sameAs": ["https://www.instagram.com/theo_deblic/",
                    "https://www.youtube.com/channel/UCQws_ztx35_bVW0bnO6KzIQ",
                    "https://www.redbullxalps.com/athlete/theo-de-blic-2021"]},
    ]}, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

html = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Théo de Blic — Acro paragliding pilot</title>
<meta name="description" content="%s">
<link rel="canonical" href="https://theodeblic.fr/">
<meta name="theme-color" content="#0A1022">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="manifest" href="/site.webmanifest">
<meta property="og:type" content="profile">
<meta property="og:site_name" content="Théo de Blic">
<meta property="og:url" content="https://theodeblic.fr/">
<meta property="og:title" content="Théo de Blic — Acro paragliding pilot">
<meta property="og:description" content="%s">
<meta property="og:image" content="https://theodeblic.fr/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Théo de Blic flying a blue and white NOVA paraglider above the lake near Chambéry">
<meta property="og:locale" content="en_GB">
<meta property="og:locale:alternate" content="fr_FR">
<meta property="profile:first_name" content="Théo">
<meta property="profile:last_name" content="de Blic">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">%s</script>
<style>%s html{background:#0A1022}body{margin:0}a{color:inherit;text-decoration:none}</style>
%s
</head>
<body>
%s
<script>%s</script>
</body>
</html>
''' % (desc, desc, LD, FONTCSS, helmet.strip(), body.strip(), js)
open(OUT + '/index.html', 'w', encoding='utf8').write(html)
print('assets', len(ids), 'bytes html', len(html))
