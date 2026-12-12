#!/usr/bin/env python3
"""Build the static site from the design files.

Reads design/*.dc.html and writes index.html, lingerie.html, shoes.html,
sneakers.html and bags.html at the repo root. Each page template is compiled
to a JSON tree that dc-runtime.js renders with React.

Run:  python3 build.py
"""
import json
import os
import re
from html.parser import HTMLParser

ROOT = os.path.dirname(os.path.abspath(__file__))
DESIGN = os.path.join(ROOT, 'design')

PAGES = [
    ('Main', 'index.html', "Nae's Collection | Lingerie, shoes, sneakers and bags",
     'Nae\'s Collection: lingerie, heels, sneakers, bags and unisex pieces. Pay by card or transfer, or order on WhatsApp.'),
    ('Lingerie', 'lingerie.html', "Lingerie | Nae's Collection", 'Lace, satin and soft structure in the burgundy room of Nae\'s Collection.'),
    ('Shoes', 'shoes.html', "Shoes | Nae's Collection", 'Stilettos, pumps and pointed heels in sizes 37 to 42 at Nae\'s Collection.'),
    ('Sneakers', 'sneakers.html', "Sneakers | Nae's Collection", 'Court classics, chunky runners and pastels in sizes 38 to 44 at Nae\'s Collection.'),
    ('Bags', 'bags.html', "Bags | Nae's Collection", 'Totes, crossbodies, satchels and top handles at Nae\'s Collection.'),
]
LINKS = {'Main': '/', 'Lingerie': '/lingerie', 'Shoes': '/shoes', 'Sneakers': '/sneakers', 'Bags': '/bags'}

VOID = {'img', 'input', 'br', 'hr', 'meta', 'link', 'source', 'area', 'col', 'embed', 'wbr', 'track', 'param'}
ATTR = {'class': 'className', 'for': 'htmlFor', 'tabindex': 'tabIndex', 'readonly': 'readOnly', 'maxlength': 'maxLength',
        'autocomplete': 'autoComplete', 'inputmode': 'inputMode', 'colspan': 'colSpan', 'rowspan': 'rowSpan',
        'autofocus': 'autoFocus', 'spellcheck': 'spellCheck', 'viewbox': 'viewBox', 'basefrequency': 'baseFrequency',
        'numoctaves': 'numOctaves', 'stddeviation': 'stdDeviation', 'attributename': 'attributeName',
        'repeatcount': 'repeatCount', 'preserveaspectratio': 'preserveAspectRatio', 'gradientunits': 'gradientUnits',
        'gradienttransform': 'gradientTransform', 'xlink:href': 'xlinkHref', 'srcset': 'srcSet', 'crossorigin': 'crossOrigin'}
EVENTS = ['Click', 'Change', 'Submit', 'MouseMove', 'MouseEnter', 'MouseLeave', 'PointerMove', 'PointerLeave',
          'PointerEnter', 'PointerDown', 'PointerUp', 'Focus', 'Blur', 'Input', 'KeyDown', 'KeyUp', 'Scroll']
EVENT_MAP = {('on' + e).lower(): 'on' + e for e in EVENTS}
TAGS = {t.lower(): t for t in ['feTurbulence', 'feDisplacementMap', 'feGaussianBlur', 'feColorMatrix', 'feOffset',
                               'feMerge', 'feMergeNode', 'feBlend', 'feComposite', 'feFlood', 'linearGradient',
                               'radialGradient', 'clipPath', 'foreignObject', 'textPath']}


def camel(name):
    return re.sub(r'-([a-z])', lambda m: m.group(1).upper(), name)


def react_attr(tag, name):
    if tag == 'dc-import':
        return camel(name)
    if name in EVENT_MAP:
        return EVENT_MAP[name]
    if name in ATTR:
        return ATTR[name]
    if '-' in name and not name.startswith(('data-', 'aria-')):
        return camel(name)
    return name


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = ['#root', {}, []]
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        tag = TAGS.get(tag, tag)
        node = [tag, {react_attr(tag, k): ('' if v is None else v) for k, v in attrs}, []]
        self.stack[-1][2].append(node)
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        tag = TAGS.get(tag, tag)
        self.stack[-1][2].append([tag, {react_attr(tag, k): ('' if v is None else v) for k, v in attrs}, []])

    def handle_endtag(self, tag):
        tag = TAGS.get(tag, tag)
        if tag in VOID:
            return
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        if not data.strip() and '\n' in data:
            return
        self.stack[-1][2].append(data)

    def handle_comment(self, data):
        pass


def blob_map():
    with open(os.path.join(DESIGN, 'blob-map.json')) as f:
        return {k: '/' + v for k, v in json.load(f).items()}


def rewrite(text, blobs):
    for k, v in blobs.items():
        text = text.replace(k, v)
    for name, url in LINKS.items():
        text = text.replace(name + '.dc.html#', '/#' if url == '/' else url + '#')
        text = text.replace(name + '.dc.html', url)
    return text


def split_design(name, blobs):
    src = open(os.path.join(DESIGN, name + '.dc.html'), encoding='utf-8').read()
    src = rewrite(src, blobs)
    head_scripts = [s for s in re.findall(r'<script src="([^"]+)"></script>', src.split('<body>')[0]) if 'support.js' not in s]
    xdc = re.search(r'<x-dc>(.*)</x-dc>', src, re.S).group(1)
    helmet = re.search(r'<helmet>(.*?)</helmet>', xdc, re.S).group(1).strip()
    body = re.sub(r'<helmet>.*?</helmet>', '', xdc, flags=re.S)
    tb = TreeBuilder()
    tb.feed(body)
    tb.close()
    root = next(n for n in tb.root[2] if isinstance(n, list))
    logic = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', src, re.S).group(1)
    return {'helmet': helmet, 'tree': root, 'logic': logic, 'scripts': head_scripts}


def safe(text):
    return text.replace('</', '<\\/')


def build():
    blobs = blob_map()
    cart = split_design('Cart', blobs)
    for name, out, title, desc in PAGES:
        page = split_design(name, blobs)
        scripts = ''.join('<script src="%s"></script>\n' % s for s in page['scripts'])
        html = '''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title}</title>
<meta name="description" content="{desc}">
<meta name="theme-color" content="#0b0708">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="/photos/logo.jpg">
<link rel="icon" href="/photos/logo.jpg">
{helmet}
{cart_helmet}
<style>html{{scroll-behavior:smooth;-webkit-text-size-adjust:100%}}</style>
<script src="/vendor/react.production.min.js"></script>
<script src="/vendor/react-dom.production.min.js"></script>
{scripts}<script src="/dc-runtime.js"></script>
</head>
<body>
<div id="app"></div>
<noscript>Nae's Collection needs JavaScript turned on.</noscript>
<script type="application/json" data-dc-template="Page">{tpl}</script>
<script type="application/json" data-dc-template="Cart">{cart_tpl}</script>
<script type="text/x-dc-logic" data-name="Cart">{cart_logic}</script>
<script type="text/x-dc-logic" data-name="Page">{logic}</script>
<script>NaeDC.mount('Page');</script>
</body>
</html>
'''.format(title=title, desc=desc, helmet=page['helmet'], cart_helmet=cart['helmet'], scripts=scripts,
           tpl=safe(json.dumps(page['tree'], ensure_ascii=False)),
           cart_tpl=safe(json.dumps(cart['tree'], ensure_ascii=False)),
           cart_logic=safe(cart['logic']), logic=safe(page['logic']))
        with open(os.path.join(ROOT, out), 'w', encoding='utf-8') as f:
            f.write(html)
        print('built', out, len(html) // 1024, 'KB')


if __name__ == '__main__':
    build()
