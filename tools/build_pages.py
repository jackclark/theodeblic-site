# Splits the single built page (out/index.html from build_static.py) into real pages:
#   /  /results/  /coaching/  /gallery/        (English)
#   /fr/  /fr/resultats/  /fr/coaching/  /fr/galerie/   (French)
# Each page keeps only its own section and its own language, gets its own title, description,
# canonical address, hreflang alternates and structured data, and links to the other pages.
# Also writes sitemap.xml.
# Usage (after build_static.py): python3 -I tools/build_pages.py /tmp/out
# Then copy /tmp/out/index.html, results/, coaching/, gallery/, fr/ and sitemap.xml into the repo.
import json, os, re, sys
from html.parser import HTMLParser

OUT = sys.argv[1]
SITE = 'https://theodeblic.fr'
ACCENT = '#5AA2FF'
src = open(os.path.join(OUT, 'index.html'), encoding='utf8').read()

URL = {
    'en': {'home': '/', 'record': '/results/', 'coaching': '/coaching/', 'gallery': '/gallery/', 'legal': '/legal-notice/'},
    'fr': {'home': '/fr/', 'record': '/fr/resultats/', 'coaching': '/fr/coaching/', 'gallery': '/fr/galerie/', 'legal': '/fr/mentions-legales/'},
}
VIEWS = ('record', 'coaching', 'gallery')
# Titles and descriptions for search results and link previews. The French ones should be checked by a French speaker.
META = {
    ('en', 'home'): ('Théo de Blic — Acro paragliding pilot',
        'Théo de Blic, professional acro paragliding pilot. Nine-time Acro World Tour champion and two-time Acro World Champion. Achievements, sponsorship and contact.'),
    ('en', 'record'): ('Results — Théo de Blic, acro paragliding pilot',
        'Every title and podium of Théo de Blic, year by year since 2006: nine Acro World Tour titles, two World Championship titles, 27 wins and 40 podiums.'),
    ('en', 'coaching'): ('Acro and SIV coaching with Théo de Blic',
        'Learn acro and SIV with nine-time Acro World Tour champion Théo de Blic: Rise Paragliding courses over the Ölüdeniz lagoon in Turkey, or private coaching one-on-one or in a small group.'),
    ('en', 'gallery'): ('Gallery — Théo de Blic, acro paragliding pilot',
        'Photos of acro paragliding pilot Théo de Blic by Luka Leroy and Fabian Gasteiger, from Chambéry to Socotra.'),
    ('fr', 'home'): ('Théo de Blic — Pilote de parapente acrobatique',
        "Théo de Blic, pilote professionnel de parapente acrobatique. Neuf fois champion de l'Acro World Tour et deux fois champion du monde d'acro. Palmarès, partenariats et contact."),
    ('fr', 'record'): ('Résultats — Théo de Blic, pilote de parapente acrobatique',
        "Tous les titres et podiums de Théo de Blic, année par année depuis 2006 : neuf titres de l'Acro World Tour, deux titres de champion du monde, 27 victoires et 40 podiums."),
    ('fr', 'coaching'): ('Coaching acro et SIV avec Théo de Blic',
        "Apprenez l'acro et le SIV avec Théo de Blic, neuf fois champion de l'Acro World Tour : stages Rise Paragliding au-dessus du lagon d'Ölüdeniz en Turquie, ou coaching privé en tête-à-tête ou en petit groupe."),
    ('fr', 'gallery'): ('Galerie — Théo de Blic, pilote de parapente acrobatique',
        'Photos du pilote de parapente acrobatique Théo de Blic par Luka Leroy et Fabian Gasteiger, de Chambéry à Socotra.'),
}
META[('en', 'legal')] = ('Legal notice — Théo de Blic', 'Legal notice and privacy information for theodeblic.fr: publisher, host, and how the site uses personal data.')
META[('fr', 'legal')] = ('Mentions légales — Théo de Blic', 'Mentions légales et confidentialité de theodeblic.fr : éditeur, hébergeur et utilisation des données personnelles.')
# The legal pages are not part of the design: their text is in tools/legal.en.html and tools/legal.fr.html.
HERE = os.path.dirname(os.path.abspath(__file__))
LEGAL_CSS = ('<style>#legal{padding:120px max(5vw,20px) 96px !important;overflow:visible}#legal::before{display:none}'
             '#legal h2{font-size:20px !important;margin:36px 0 8px;color:#EAF0FF;font-family:"Space Grotesk",sans-serif}'
             '#legal p{margin:0 0 14px}#legal a{color:#5AA2FF;text-decoration:underline}'
             '#legal mark{background:#F2B84B;color:#0A1022;padding:0 4px;border-radius:3px}</style>')

LOCALE = {'en': 'en_GB', 'fr': 'fr_FR'}
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


class Top(HTMLParser):
    """Finds the direct children of <main> and their start/end offsets in the source."""
    def __init__(self, text):
        super().__init__(convert_charrefs=False)
        self.lines = [0]
        for m in re.finditer('\n', text): self.lines.append(m.end())
        self.text, self.depth, self.in_main, self.kids, self.cur = text, 0, False, [], None
        self.feed(text)

    def off(self):
        l, c = self.getpos(); return self.lines[l - 1] + c

    def handle_starttag(self, tag, attrs):
        if tag == 'main' and not self.in_main:
            self.in_main, self.depth = True, 0; return
        if not self.in_main or tag in VOID: return
        if self.depth == 0:
            self.cur = [tag, dict(attrs).get('id'), self.off(), None]
        self.depth += 1

    def handle_startendtag(self, tag, attrs):
        if self.in_main and self.depth == 0:
            o = self.off(); self.kids.append([tag, dict(attrs).get('id'), o, self.text.index('>', o) + 1])

    def handle_endtag(self, tag):
        if not self.in_main or tag in VOID: return
        if tag == 'main' and self.depth == 0:
            self.in_main = False; return
        self.depth -= 1
        if self.depth == 0 and self.cur:
            o = self.off(); self.cur[3] = self.text.index('>', o) + 1; self.kids.append(self.cur); self.cur = None


head, body = src[:src.index('</head>')], src[src.index('</head>'):]
m0, m1 = body.index('<main id="main">') + len('<main id="main">'), body.index('</main>')
kids = Top(body).kids
assert {k[1] for k in kids} >= {'top', 'record', 'coaching', 'gallery', 'contact'}, [k[1] for k in kids]


def href_for(lang, view, target):
    """Where an in-page link to #target should point from page (lang, view)."""
    u = URL[lang]
    if target in VIEWS or target == 'legal': return u[target]
    if target in ('learn-rise', 'private-coaching'):
        return '#' + target if view == 'coaching' else u['coaching'] + '#' + target
    if target == 'top': return '#top' if view == 'home' else u['home']
    return '#' + target if view == 'home' else u['home'] + '#' + target


def page_body(lang, view):
    other = 'fr' if lang == 'en' else 'en'
    b = body
    # 1. keep only this page's sections inside <main>
    if view == 'legal':
        inner = LEGAL_CSS + open(os.path.join(HERE, 'legal.%s.html' % lang), encoding='utf8').read()
    else:
        keep = [k for k in kids if (k[1] not in VIEWS) == (view == 'home') and (view == 'home' or k[1] == view)]
        inner = '\n'.join(b[k[2]:k[3]] for k in keep)
    b = b[:m0] + '\n' + inner + '\n' + b[m1:]
    # 2. only this language
    b = re.sub(r'<span class="l-%s(?: vh)?">.*?</span>' % other, '', b, flags=re.S)
    b = re.sub(r'<option data-en="([^"]*)" data-fr="([^"]*)">[^<]*</option>',
               lambda m: '<option>%s</option>' % (m.group(1) if lang == 'en' else m.group(2)), b)
    b = b.replace('<div id="site" class="lang-en"',
                  '<div id="site" class="lang-%s%s"' % (lang, '' if view in ('home', 'legal') else ' page-' + view), 1)
    # 3. links: every in-page link goes to the right page; the menu marks the current page
    def fix(m):
        tag = m.group(0)
        t = re.search(r'href="#([a-z-]+)"', tag).group(1)
        nav = re.search(r'data-navlink="([a-z]+)"', tag)
        tag = re.sub(r' data-nav="[a-z-]+"| data-navlink="[a-z]+"', '', tag)
        tag = tag.replace('href="#%s"' % t, 'href="%s"' % href_for(lang, view, t), 1)
        if nav and nav.group(1) == view:
            tag = tag.replace('style="', 'aria-current="page" style="color: %s; ' % ACCENT, 1)
        return tag
    b = re.sub(r'<a href="#[a-z-]+"[^>]*>', fix, b)
    assert 'data-nav' not in b
    # 4. language switch: links to the same page in the other language
    def lang_link(m):
        code = m.group(1).lower(); cur = code == lang
        style = ('display: inline-flex; align-items: center; justify-content: center; box-sizing: border-box; '
                 'min-height: 44px; min-width: 44px; padding: 0 12px; border-bottom: 2px solid %s; color: %s'
                 % (ACCENT if cur else 'transparent', '#EAF0FF' if cur else '#9FB0D6'))
        name = 'English' if code == 'en' else 'Français'
        return ('<a href="%s" hreflang="%s" lang="%s" data-lang-link="%s"%s title="%s" style="%s">%s</a>'
                % (URL[code][view], code, code, code, ' aria-current="true"' if cur else '', name, style, m.group(1)))
    b, n = re.subn(r'<button type="button" id="btn-(?:en|fr)" aria-pressed="(?:true|false)" style="[^"]*">(EN|FR)</button>', lang_link, b)
    assert n == 2, n
    return b


def ld(lang, view):
    u = SITE + URL[lang][view]; title, desc = META[(lang, view)]
    person = {"@type": "Person", "@id": SITE + "/#theo", "name": "Théo de Blic", "url": SITE + "/",
              "image": SITE + "/og-image.jpg", "description": META[('en', 'home')][1],
              "jobTitle": "Professional acro paragliding pilot", "nationality": {"@type": "Country", "name": "France"},
              "knowsAbout": ["Acro paragliding", "Paragliding", "SIV training"],
              "award": ["Acro World Tour champion (nine times)", "Acro World Champion (twice)"],
              "affiliation": {"@type": "Organization", "name": "Rise Paragliding", "url": "https://riseparagliding.com"},
              "sponsor": {"@type": "Organization", "name": "NOVA Paragliders", "url": "https://www.nova.eu"},
              "sameAs": ["https://www.instagram.com/theo_deblic/",
                         "https://www.youtube.com/channel/UCQws_ztx35_bVW0bnO6KzIQ",
                         "https://www.redbullxalps.com/athlete/theo-de-blic-2021"]}
    website = {"@type": "WebSite", "@id": SITE + "/#website", "url": SITE + "/", "name": "Théo de Blic",
               "inLanguage": ["en", "fr"], "about": {"@id": SITE + "/#theo"}}
    page = {"@type": "ProfilePage" if view == 'home' else ("CollectionPage" if view == 'gallery' else "WebPage"),
            "@id": u + "#page", "url": u, "name": title, "description": desc, "inLanguage": lang,
            "isPartOf": {"@id": SITE + "/#website"}}
    if view == 'home': page["mainEntity"] = {"@id": SITE + "/#theo"}
    else:
        page["about"] = {"@id": SITE + "/#theo"}
        page["breadcrumb"] = {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Théo de Blic", "item": SITE + URL[lang]['home']},
            {"@type": "ListItem", "position": 2, "name": title.split(' — ')[0], "item": u}]}
    return json.dumps({"@context": "https://schema.org", "@graph": [website, page, person]},
                      ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def page_head(lang, view):
    h = head
    title, desc = META[(lang, view)]
    u = SITE + URL[lang][view]
    esc = lambda t: t.replace('&', '&amp;').replace('"', '&quot;')
    h = h.replace('<html lang="en">', '<html lang="%s">' % lang, 1)
    h = re.sub(r'<title>[^<]*</title>', '<title>%s</title>' % esc(title), h, count=1)
    for prop in ('og:title',):
        h = re.sub(r'<meta property="%s" content="[^"]*">' % prop, '<meta property="%s" content="%s">' % (prop, esc(title)), h)
    h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % esc(desc), h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % esc(desc), h)
    h = re.sub(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="%s">' % u, h)
    h = re.sub(r'<meta property="og:locale" content="[^"]*">', '<meta property="og:locale" content="%s">' % LOCALE[lang], h)
    h = re.sub(r'<meta property="og:locale:alternate" content="[^"]*">',
               '<meta property="og:locale:alternate" content="%s">' % LOCALE['fr' if lang == 'en' else 'en'], h)
    if view != 'home': h = h.replace('<meta property="og:type" content="profile">', '<meta property="og:type" content="website">')
    alt = ('<link rel="canonical" href="%s">\n<link rel="alternate" hreflang="en" href="%s">\n'
           '<link rel="alternate" hreflang="fr" href="%s">\n<link rel="alternate" hreflang="x-default" href="%s">'
           % (u, SITE + URL['en'][view], SITE + URL['fr'][view], SITE + URL['en'][view]))
    h, n = re.subn(r'<link rel="canonical" href="[^"]*">', alt, h); assert n == 1
    h, n = re.subn(r'<script type="application/ld\+json">.*?</script>',
                   lambda m: '<script type="application/ld+json">%s</script>' % ld(lang, view), h, flags=re.S); assert n == 1
    return h


written = []
for lang in ('en', 'fr'):
    for view in ('home',) + VIEWS + ('legal',):
        html = page_head(lang, view) + page_body(lang, view)
        # files are now served from several folders: make asset and font paths absolute
        html = re.sub(r'(["(])(assets|fonts)/', r'\1/\2/', html)
        assert '{{' not in html
        path = URL[lang][view].strip('/')
        d = os.path.join(OUT, path) if path else OUT
        os.makedirs(d, exist_ok=True)
        open(os.path.join(d, 'index.html'), 'w', encoding='utf8').write(html)
        written.append((URL[lang][view], len(html)))

# sitemap with the language alternates
import datetime
today = datetime.date.today().isoformat()
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for lang in ('en', 'fr'):
    for view in ('home',) + VIEWS:
        sm.append('  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>' % (SITE + URL[lang][view], today))
        for l2 in ('en', 'fr'):
            sm.append('    <xhtml:link rel="alternate" hreflang="%s" href="%s"/>' % (l2, SITE + URL[l2][view]))
        sm.append('    <xhtml:link rel="alternate" hreflang="x-default" href="%s"/>\n  </url>' % (SITE + URL['en'][view]))
sm.append('</urlset>\n')
open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf8').write('\n'.join(sm))
for u, n in written: print('%-22s %7d bytes' % (u, n))
todo = [l for l in ('en', 'fr') if re.search(r'TO FILL|À COMPLÉTER', open(os.path.join(HERE, 'legal.%s.html' % l), encoding='utf8').read())]
if todo: print('WARNING: the legal notice still has blanks to fill (%s). Do not deploy it to the live site.' % ', '.join(todo))
