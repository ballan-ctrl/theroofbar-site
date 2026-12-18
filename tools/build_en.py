"""Build en/index.html from the Spanish index.html using i18n/en.json.
Run from the repo root:  python3 tools/build_en.py"""
import json, re, os
from urllib.parse import urlsplit, parse_qs, urlencode, urlunsplit, quote
from bs4 import BeautifulSoup, NavigableString, Comment

EN = json.load(open('i18n/en.json', encoding='utf-8'))
html = open('index.html', encoding='utf-8').read()
soup = BeautifulSoup(html, 'html.parser')
norm = lambda t: re.sub(r'\s+', ' ', t).strip()
missing = set()

# visible text
for node in soup.body.find_all(string=True):
    if isinstance(node, Comment) or node.parent.name in ('script', 'style'):
        continue
    key = norm(str(node))
    if not key:
        continue
    if key in EN:
        lead = re.match(r'^\s*', str(node)).group(0); trail = re.search(r'\s*$', str(node)).group(0)
        node.replace_with(NavigableString(lead + EN[key] + trail))
    elif re.search(r'[a-záéíóúñ]{3,}', key, re.I):
        missing.add(key)

# attributes
for el in soup.body.find_all(True):
    for a in ('alt', 'aria-label', 'title'):
        v = el.get(a)
        if v and v in EN and not el.find_parent(class_='lang'):
            el[a] = EN[v]
    href = el.get('href') if el.name == 'a' else None
    if href and 'wa.me' in href:
        u = urlsplit(href); q = parse_qs(u.query)
        if 'text' in q and q['text'][0] in EN:
            el['href'] = urlunsplit((u.scheme, u.netloc, u.path, urlencode({'text': EN[q['text'][0]]}, quote_via=quote), u.fragment))

# language switch: mark English as current
for a in soup.select('.lang a'):
    if a.get('href') == '/en/': a['aria-current'] = 'page'
    elif a.has_attr('aria-current'): del a['aria-current']
lang_nav = soup.select_one('.lang')
if lang_nav and lang_nav.get('aria-label') in EN: lang_nav['aria-label'] = EN[lang_nav['aria-label']]

# head
soup.html['lang'] = 'en'
soup.title.string = 'The Roof Bar | Bar & Nightclub on 5th Avenue, Playa del Carmen'
def meta(attr, name, content):
    m = soup.find('meta', attrs={attr: name}); m['content'] = content
meta('name', 'description', "Bar and nightclub on Fifth Avenue in Playa del Carmen. Grand opening Sat Dec 26 and New Year's Eve party with DJ Quiwo. Private VIP, only 3 tables. No cover. Book on WhatsApp.")
meta('property', 'og:description', "Grand opening Dec 26 · New Year's Eve Dec 31 · with Quiwo. Private VIP, only 3 tables. No cover. Book on WhatsApp.")
meta('property', 'og:locale', 'en_US'); meta('property', 'og:locale:alternate', 'es_MX')
meta('property', 'og:image', 'https://theroofplaya.com/media/og-en.jpg')
meta('property', 'og:url', 'https://theroofplaya.com/en/')
soup.find('link', rel='canonical')['href'] = 'https://theroofplaya.com/en/'

os.makedirs('en', exist_ok=True)
open('en/index.html', 'w', encoding='utf-8').write(str(soup))
print('built en/index.html')
if missing:
    print('NOT TRANSLATED (check):'); [print('  -', m) for m in sorted(missing)]
