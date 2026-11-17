#!/usr/bin/env python3
"""Extract readable WeChat article text; Python standard library only."""
import argparse
import json
import re
import sys
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

MAX_BYTES = 8 * 1024 * 1024
VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'param', 'source', 'track', 'wbr'}
BLOCK = {'p', 'div', 'section', 'article', 'blockquote', 'li', 'ul', 'ol', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'table', 'tr'}
SKIP = {'script', 'style', 'noscript', 'template'}


def validate_url(url):
    p = urllib.parse.urlsplit(url)
    if (p.scheme != 'https' or p.netloc != 'mp.weixin.qq.com' or
            not (p.path == '/s' or p.path.startswith('/s/')) or p.fragment or
            any(ord(c) < 33 or ord(c) == 127 for c in url)):
        raise ValueError('Expected HTTPS mp.weixin.qq.com/s/... or /s?... article URL')
    return url


class SafeRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        try:
            validate_url(newurl)
        except ValueError as exc:
            raise ValueError('Blocked redirect outside allowed HTTPS article URLs (possibly verification/challenge)') from exc
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def fetch(url, timeout=20):
    validate_url(url)
    opener = urllib.request.build_opener(SafeRedirect())
    request = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (compatible; WeChatTextExtractor/1.0)'})
    with opener.open(request, timeout=timeout) as response:
        final_url = validate_url(response.geturl())
        raw = response.read(MAX_BYTES + 1)
        if len(raw) > MAX_BYTES:
            raise ValueError('Response exceeds 8 MiB limit')
        return raw.decode('utf-8-sig', errors='replace'), final_url


class ArticleParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.stack = []
        self.parts = []
        self.captures = {'title': [], 'author': []}
        self.meta = {}
        self.found = False
        self.closed = False
        self.images = 0
        self.links = []

    def active(self, key):
        return any(frame[1] == key for frame in self.stack)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'meta':
            key = attrs.get('property', attrs.get('name', '')).lower()
            self.meta[key] = attrs.get('content', '')
        suppressed = self.active('skip') or tag in SKIP
        marker = 'skip' if suppressed else None
        if not suppressed:
            if attrs.get('id') == 'js_content' and not self.found:
                marker = 'body'
                self.found = True
            elif attrs.get('id') == 'activity-name':
                marker = 'title'
            elif attrs.get('id') == 'js_name':
                marker = 'author'
            if self.active('body'):
                if tag in BLOCK or tag in {'br', 'hr'}:
                    self.parts.append('\n')
                if tag == 'img':
                    self.images += 1
                if tag == 'a':
                    href = attrs.get('href', '')
                    if urllib.parse.urlsplit(href).scheme in {'https', 'http'}:
                        marker = ('link', href)
                        self.links.append(href)
        if tag not in VOID:
            self.stack.append((tag, marker))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        index = next((i for i in range(len(self.stack)-1, -1, -1) if self.stack[i][0] == tag), None)
        if index is None:
            return
        frames = self.stack[index:]
        if not self.active('skip') and self.active('body'):
            for _, marker in frames:
                if isinstance(marker, tuple):
                    self.parts.append(' (' + marker[1] + ')')
            if tag in BLOCK:
                self.parts.append('\n')
        if any(marker == 'body' for _, marker in frames):
            self.closed = True
        del self.stack[index:]

    def handle_data(self, data):
        if self.active('skip'):
            return
        if self.active('body'):
            self.parts.append(data)
        for key in self.captures:
            if self.active(key):
                self.captures[key].append(data)


def clean(text):
    return re.sub(r'\s+', ' ', text.replace('\u200b', '')).strip()


def extract(html, source, method):
    parser = ArticleParser()
    parser.feed(html)
    parser.close()
    paragraphs = [clean(line) for line in ''.join(parser.parts).splitlines() if clean(line)]
    body = '\n\n'.join(paragraphs)
    # Link destinations alone are not article text.
    prose = re.sub(r'https?://\S+', '', body)
    has_text = bool(re.search(r'[^\W_]', prose, re.UNICODE))
    status = ('body-extracted' if parser.closed else 'incomplete-body') if has_text else ('image-only' if parser.images else 'no-body')
    ok = has_text and parser.found and parser.closed
    result = {
        'title': clean(''.join(parser.captures['title'])) or clean(parser.meta.get('og:title', '')),
        'author': clean(''.join(parser.captures['author'])) or clean(parser.meta.get('author', '')),
        'source': source, 'extraction_method': method, 'status': status,
        'completeness_caveat': 'Readable HTML text only; not a completeness guarantee. Images, embedded media and dynamically loaded content are not transcribed; no OCR performed.',
        'image_count': parser.images, 'paragraph_count': len(paragraphs),
        'character_count': len(body), 'body_container_found': parser.found,
        'body_container_closed': parser.closed, 'links': parser.links,
    }
    return body, result, ok


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--url', required=True, help='Original WeChat article URL (also required for saved HTML provenance)')
    ap.add_argument('--html-file', type=Path)
    ap.add_argument('--output', required=True, type=Path)
    ap.add_argument('--json-output', required=True, type=Path)
    ap.add_argument('--timeout', type=float, default=20)
    args = ap.parse_args(argv)
    try:
        validate_url(args.url)
        if not 0 < args.timeout <= 120:
            raise ValueError('Timeout must be >0 and <=120 seconds')
        if args.output.resolve() == args.json_output.resolve():
            raise ValueError('Text and JSON output paths must differ')
        if args.html_file:
            with args.html_file.open('rb') as stream:
                raw = stream.read(MAX_BYTES + 1)
            if len(raw) > MAX_BYTES:
                raise ValueError('Saved HTML exceeds 8 MiB limit')
            html, source, method = raw.decode('utf-8-sig', errors='replace'), args.url, 'saved-html'
        else:
            html, source = fetch(args.url, args.timeout)
            method = 'direct-https'
        body, metadata, ok = extract(html, source, method)
        text = '\n'.join(filter(None, [metadata['title'], metadata['author'], 'Source: ' + source, '', body]))
        args.output.write_text(text + '\n', encoding='utf-8')
        args.json_output.write_text(json.dumps(metadata, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        print(json.dumps(metadata, ensure_ascii=False))
        return 0 if ok else 2
    except (OSError, ValueError) as exc:
        print('Extraction failed: ' + str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
