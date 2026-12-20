#!/usr/bin/env python3
"""Check generated pages, local links, fragments, and CSS assets before publishing."""

import argparse
from html.parser import HTMLParser
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
        self.ids = set()
        self.errors = []
        self.headings = 0
        self.base_path = ''

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if tag == 'html':
            self.base_path = attrs.get('data-base-path', '')
        if tag == 'h1':
            self.headings += 1
        if 'id' in attrs:
            if attrs['id'] in self.ids:
                self.errors.append(f'duplicate ID: {attrs["id"]}')
            self.ids.add(attrs['id'])
        if tag == 'img' and 'alt' not in attrs:
            self.errors.append('image missing alternative text')
        for name in ('href', 'src', 'poster'):
            if name in attrs:
                self.urls.append(attrs[name])


def check(directory):
    root = Path(directory).resolve()
    if not (root / 'index.html').is_file():
        raise SystemExit(f'Missing website entry point: {root / "index.html"}')
    pages = {}
    for path in root.rglob('*.html'):
        parsed = Page()
        parsed.feed(path.read_text())
        pages[path] = parsed
    base_path = pages[root / 'index.html'].base_path
    errors = []
    checked = 0

    def inspect(url, source):
        nonlocal checked
        parsed = urlsplit(url)
        if parsed.scheme or parsed.netloc:
            return
        checked += 1
        path = unquote(parsed.path)
        if path.startswith('/'):
            if base_path and not path.startswith(base_path + '/'):
                errors.append(f'{source.relative_to(root)}: URL is outside the site base path: {url}')
                return
            path = path[len(base_path):] if base_path else path
            target = root / path.lstrip('/')
        elif path:
            target = source.parent / path
        else:
            target = source
        target = target.resolve()
        if not target.is_relative_to(root):
            errors.append(f'{source.relative_to(root)}: URL leaves the deployment directory: {url}')
            return
        if target.is_dir():
            target /= 'index.html'
        if not target.is_file():
            errors.append(f'{source.relative_to(root)}: missing local file: {url}')
        elif parsed.fragment and target in pages and unquote(parsed.fragment) not in pages[target].ids:
            errors.append(f'{source.relative_to(root)}: missing fragment: {url}')

    for path, parsed in pages.items():
        errors.extend(f'{path.relative_to(root)}: {error}' for error in parsed.errors)
        if parsed.headings != 1:
            errors.append(f'{path.relative_to(root)}: expected one main heading')
        if parsed.base_path != base_path:
            errors.append(f'{path.relative_to(root)}: inconsistent site base path')
        for url in parsed.urls:
            inspect(url, path)
    for path in root.rglob('*.css'):
        for match in re.finditer(r'''url\(\s*['"]?([^'"\s)]+)''', path.read_text()):
            inspect(match[1], path)
    if errors:
        raise SystemExit('\n'.join(errors))
    print(f'Checked {len(pages)} HTML pages and {checked} local URLs; base path: {base_path or "/"}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('directory', nargs='?', default='dist')
    args = parser.parse_args()
    check(args.directory)
