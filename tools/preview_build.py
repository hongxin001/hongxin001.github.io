# Hand-rolled stand-in for `hugo` (no binary available here): rebuilds the
# multi-page preview under public/ from the current single-page output.
import io, os, re, sys

SRC = 'public/index.html'
doc = io.open(SRC, encoding='utf-8').read()

# --- carve the page apart -------------------------------------------------
head = re.search(r'<head>(.*?)</head>', doc, re.S).group(1)
head = re.sub(r'\s*<script[^>]*livereload[^<]*</script>', '', head)
head = re.sub(r'<title>.*?</title>', '<title>__TITLE__</title>', head, flags=re.S)

starts = [(m.group(1), m.start()) for m in re.finditer(r'<section id="([^"]+)"', doc)]
sections = {}
for i, (name, s) in enumerate(starts):
    end = starts[i + 1][1] if i + 1 < len(starts) else len(doc)
    chunk = doc[s:end]
    close = chunk.rindex('</section>') + len('</section>')
    sections[name] = chunk[:close]

# the bibtex payload lives right after the publications section
bibscript = re.search(r'<script>\s*window\.bibtexData\s*=.*?</script>', doc, re.S).group(0)

PAGES = [
    ('index.html',              'Hongxin Wei',              './',  'home',         ['about', 'news', 'service']),
    ('publications/index.html', 'Publications · Hongxin Wei', '../', 'publications', ['publications']),
    ('members/index.html',      'Members · Hongxin Wei',      '../', 'members',      ['students']),
]
NAV = [('home', 'Home', ''), ('publications', 'Publications', 'publications/'), ('members', 'Members', 'members/')]

for path, title, prefix, current, names in PAGES:
    h = head.replace('__TITLE__', title).replace('href="./', 'href="' + prefix)
    links = ''.join(
        '<li><a href="{}{}"{}>{}</a></li>'.format(prefix, href, ' class="active"' if key == current else '', label)
        for key, label, href in NAV)
    nav = ('<nav class="top-nav" id="top-nav"><div class="container nav-inner">'
           '<a href="{p}" class="nav-brand">Hongxin Wei</a>'
           '<button class="nav-toggle" id="nav-toggle" aria-label="Toggle navigation"><i class="fas fa-bars"></i></button>'
           '<ul class="nav-links" id="nav-links">{l}</ul></div></nav>').format(p=prefix, l=links)
    body = ''.join(sections[n] for n in names)
    body = body.replace('src="./', 'src="' + prefix).replace('href="./', 'href="' + prefix)
    if 'publications' in names:
        body += bibscript
    html = ('<!DOCTYPE html>\n<html lang="en">\n<head>{h}</head>\n<body>{nav}\n<main class="container">{b}</main>\n'
            '<script src="{p}js/main.min.js"></script>\n<script src="{p}js/bibtex.min.js"></script>\n'
            '</body>\n</html>\n').format(h=h, nav=nav, b=body, p=prefix)
    out = os.path.join('public', path)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    io.open(out, 'w', encoding='utf-8').write(html)
    print('wrote', out, len(html), 'bytes')

# --- assets ---------------------------------------------------------------
css = io.open('assets/css/main.css', encoding='utf-8').read()
css = re.sub(r'/\*.*?\*/', '', css, flags=re.S)
css = re.sub(r'\s*([{};:,>~])\s*', r'\1', css)
css = re.sub(r'\s+', ' ', css).strip().replace(';}', '}')
io.open('public/css/main.min.css', 'w', encoding='utf-8').write(css)
for js in ('main', 'bibtex'):
    io.open('public/js/%s.min.js' % js, 'w', encoding='utf-8').write(
        io.open('assets/js/%s.js' % js, encoding='utf-8').read())
print('assets refreshed')
