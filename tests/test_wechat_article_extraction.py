import importlib.util
from pathlib import Path
import unittest
import urllib.request
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / 'skills/wechat-article-extraction/scripts/extract_wechat.py'
spec = importlib.util.spec_from_file_location('wechat', SCRIPT)
w = importlib.util.module_from_spec(spec)
spec.loader.exec_module(w)
URL = 'https://mp.weixin.qq.com/s/synthetic'


class ExtractionTests(unittest.TestCase):
    def test_nested_entities_breaks_and_metadata(self):
        html = '''<meta property="og:title" content="Fallback"><h1 id="activity-name">Test &amp; title</h1><a id="js_name">Author</a><div id="js_content"><section><h2>Heading</h2><p>One <b>bold &amp; clear</b><br>Two&nbsp;words</p><p><a href="https://example.com/reference">Source link</a></p></section></div><p>outside</p>'''
        body, meta, ok = w.extract(html, URL, 'saved-html')
        self.assertTrue(ok)
        self.assertEqual(body, 'Heading\n\nOne bold & clear\n\nTwo words\n\nSource link (https://example.com/reference)')
        self.assertEqual(meta['title'], 'Test & title')
        self.assertEqual(meta['author'], 'Author')
        self.assertNotIn('outside', body)
        self.assertEqual(meta['paragraph_count'], 4)

    def test_challenge_and_metadata_only(self):
        for html in ['<title>Verify access</title><p>CAPTCHA</p>', '<meta property="og:title" content="Title only">']:
            body, meta, ok = w.extract(html, URL, 'saved-html')
            self.assertFalse(ok)
            self.assertEqual(body, '')
            self.assertEqual(meta['status'], 'no-body')

    def test_images_not_full_text(self):
        _, meta, ok = w.extract('<div id="js_content"><img src="x" alt="not OCR"></div>', URL, 'saved-html')
        self.assertFalse(ok)
        self.assertEqual(meta['status'], 'image-only')
        self.assertEqual(meta['image_count'], 1)

    def test_scripts_and_styles_suppressed(self):
        body, _, ok = w.extract('<div id="js_content"><script>malicious()</script><style>secret</style><template>hidden</template><p>Visible</p></div>', URL, 'saved-html')
        self.assertTrue(ok)
        self.assertEqual(body, 'Visible')

    def test_truncated_body(self):
        _, meta, ok = w.extract('<div id="js_content"><p>Partial</p>', URL, 'saved-html')
        self.assertFalse(ok)
        self.assertEqual(meta['status'], 'incomplete-body')

    def test_url_validation(self):
        for url in [URL, 'https://mp.weixin.qq.com/s?__biz=synthetic&mid=1']:
            self.assertEqual(w.validate_url(url), url)
        for url in ['http://mp.weixin.qq.com/s/a', 'https://evil.test/s/a', 'https://mp.weixin.qq.com.evil.test/s/a', 'https://user' + '@' + 'mp.weixin.qq.com/s/a', 'https://mp.weixin.qq.com:443/s/a', 'https://mp.weixin.qq.com/other', URL+'#fragment', URL+'\n']:
            with self.subTest(url=url), self.assertRaises(ValueError):
                w.validate_url(url)

    def test_redirect_validation(self):
        handler = w.SafeRedirect()
        req = urllib.request.Request(URL)
        for target in ['https://evil.test/s/a', 'http://mp.weixin.qq.com/s/a', 'https://mp.weixin.qq.com/verify']:
            with self.assertRaises(ValueError):
                handler.redirect_request(req, None, 302, 'Found', {}, target)
        self.assertEqual(handler.redirect_request(req, None, 302, 'Found', {}, URL).full_url, URL)

    def test_fetch_bound_and_final_url(self):
        class Response:
            def __enter__(self): return self
            def __exit__(self, *args): pass
            def geturl(self): return URL
            def read(self, size): return b'x' * size
        with patch.object(w.urllib.request, 'build_opener') as opener:
            opener.return_value.open.return_value = Response()
            with self.assertRaisesRegex(ValueError, '8 MiB'):
                w.fetch(URL)


if __name__ == '__main__':
    unittest.main()
