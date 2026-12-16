#!/usr/bin/env python3
"""Builds the legal pages from _legal/<lang>/*.md.

Run from the repo root:  python3 _tools/build_legal.py

Sources use a small Markdown subset (## headings, "- " bullets, paragraphs,
**bold**) so the app can import the same files. Output:
  /terms/<lang>/, /privacy/<lang>/            summaries
  /terms-full/<lang>/, /privacy-full/<lang>/  full binding texts
Folders starting with "_" are not published by GitHub Pages (Jekyll).
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
UPDATED = {'he': '16 בדצמבר 2026', 'en': '16 December 2026'}
EMAIL = 'susa.abir.app@gmail.com'

T = {
    'he': {
        'dir': 'rtl', 'site': 'סוסה', 'other': 'en', 'other_label': 'English',
        'updated': 'עודכן לאחרונה: {}',
        'home': 'חזרה לדף הבית', 'copy': '© אביר ועמית',
        'terms': 'תנאי שימוש', 'privacy': 'מדיניות פרטיות',
        'terms-full': 'תנאי שימוש: הנוסח המלא', 'privacy-full': 'מדיניות פרטיות: הנוסח המלא',
        'to_full': {'terms': 'זה התקציר. <a href="{}">לנוסח המלא והמחייב של תנאי השימוש</a>',
                    'privacy': 'זה התקציר. <a href="{}">לנוסח המלא והמחייב של מדיניות הפרטיות</a>'},
        'to_short': {'terms': 'זה הנוסח המלא והמחייב. <a href="{}">לתקציר בשפה של בני אדם</a>',
                     'privacy': 'זה הנוסח המלא והמחייב. <a href="{}">לתקציר בשפה של בני אדם</a>'},
        'desc': {'terms': 'תנאי השימוש באפליקציית סוסה: משימות בשביל הכיף, אחריות שלכם.',
                 'privacy': 'מדיניות הפרטיות של אפליקציית סוסה: הכל נשמר רק בטלפון.'},
    },
    'en': {
        'dir': 'ltr', 'site': 'Susa', 'other': 'he', 'other_label': 'עברית',
        'updated': 'Last updated: {}',
        'home': 'Back to home', 'copy': '© Abir & Amit',
        'terms': 'Terms of Use', 'privacy': 'Privacy Policy',
        'terms-full': 'Terms of Use: full text', 'privacy-full': 'Privacy Policy: full text',
        'to_full': {'terms': 'This is the summary. <a href="{}">Read the full, binding Terms of Use</a>',
                    'privacy': 'This is the summary. <a href="{}">Read the full, binding Privacy Policy</a>'},
        'to_short': {'terms': 'This is the full, binding text. <a href="{}">Read the plain-language summary</a>',
                     'privacy': 'This is the full, binding text. <a href="{}">Read the plain-language summary</a>'},
        'desc': {'terms': 'Susa Terms of Use: tasks are for fun, and you are responsible for what you do.',
                 'privacy': 'Susa Privacy Policy: everything stays on your phone.'},
    },
}


def inline(s):
    s = html.escape(s, quote=False)
    s = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', s)
    return s.replace(EMAIL, f'<a href="mailto:{EMAIL}">{EMAIL}</a>')


def md_to_html(text):
    out, items = [], []
    def flush():
        if items:
            out.append('  <ul>\n' + ''.join(f'    <li>{i}</li>\n' for i in items) + '  </ul>')
            items.clear()
    for block in re.split(r'\n\s*\n', text.strip()):
        for line in block.split('\n'):
            line = line.strip()
            if line.startswith('- '):
                items.append(inline(line[2:]))
                continue
            flush()
            if line.startswith('## '):
                out.append(f'  <h2>{inline(line[3:])}</h2>')
            elif line:
                out.append(f'  <p>{inline(line)}</p>')
        if not block.lstrip().startswith('- '):
            flush()
    flush()
    return '\n'.join(out)


def page(lang, doc, full):
    t = T[lang]
    key = f'{doc}-full' if full else doc
    body = md_to_html((ROOT / '_legal' / lang / f'{key}.md').read_text(encoding='utf-8'))
    banner = (t['to_short'][doc].format(f'/{doc}/{lang}/') if full
              else t['to_full'][doc].format(f'/{doc}-full/{lang}/'))
    other_doc = 'privacy' if doc == 'terms' else 'terms'
    return f'''<!doctype html>
<html lang="{lang}" dir="{t['dir']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{t[key]} · {t['site']}</title>
<meta name="description" content="{t['desc'][doc]}">
<link rel="alternate" hreflang="{t['other']}" href="/{key}/{t['other']}/">
<link rel="icon" href="/icon.png">
<link rel="stylesheet" href="/style.css">
</head>
<body>
<div class="wrap">
  <header class="top"><img src="/icon.png" alt=""><a href="/">{t['site']}</a><a class="lang" href="/{key}/{t['other']}/" lang="{t['other']}">{t['other_label']}</a></header>

  <p class="note">{banner}</p>

  <h1>{t[key]}</h1>
  <p class="muted">{t['updated'].format(UPDATED[lang])}</p>

{body}

  <footer>
    <a href="/">{t['home']}</a>
    <a href="/{other_doc}/{lang}/">{t[other_doc]}</a>
    <span>{t['copy']}</span>
  </footer>
</div>
</body>
</html>
'''


def main():
    for lang in T:
        for doc in ('terms', 'privacy'):
            for full in (False, True):
                d = ROOT / (f'{doc}-full' if full else doc) / lang
                d.mkdir(parents=True, exist_ok=True)
                (d / 'index.html').write_text(page(lang, doc, full), encoding='utf-8')
                print('wrote', d.relative_to(ROOT))


if __name__ == '__main__':
    main()
