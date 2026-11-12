#!/usr/bin/env python3
"""빌드와 실제 브라우저 동작 검사. python3 tools/smoke_test.py

Playwright와 Chromium 필요. --fetch-assets는 브라우저에 프록시 CA가 없는
환경에서만 사용: 공개 CDN 자산을 TLS 검증을 유지하는 urllib로 받아 전달해요.
인증서 검증을 끄거나 브라우저의 신뢰 설정을 변경하지 않아요.
"""
import functools
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.request import Request, urlopen

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
PAGES = ['index.html', 'advanced.html', 'sound-editing.html', 'effects.html', 'connect-setup.html']
FETCH_ASSETS = '--fetch-assets' in sys.argv
if FETCH_ASSETS:
    sys.argv.remove('--fetch-assets')


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *_):
        pass


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(QuietHandler, directory=str(ROOT)))
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f'http://127.0.0.1:{cls.server.server_port}/'
        cls.pw = sync_playwright().start()
        cls.browser = cls.pw.chromium.launch(executable_path=shutil.which('chromium') or None, headless=True)
        cls.asset_cache = {}

    @classmethod
    def tearDownClass(cls):
        cls.browser.close()
        cls.pw.stop()
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        self.context = self.browser.new_context(viewport={'width': 1440, 'height': 1080}, reduced_motion='reduce')
        self.errors = []
        self.failures = []
        self.page = self.context.new_page()
        self.page.set_default_timeout(10000)
        self.page.on('pageerror', lambda error: self.errors.append(str(error)))
        self.page.on('requestfailed', lambda request: self.failures.append((request.url, request.failure)))
        if FETCH_ASSETS:
            self.context.route(re.compile(r'^https://(?:cdn\.tailwindcss\.com|fonts\.googleapis\.com|fonts\.gstatic\.com)/'), self.fetch_asset)

    def fetch_asset(self, route):
        url = route.request.url
        if url not in self.asset_cache:
            request = Request(url, headers={'User-Agent': route.request.headers.get('user-agent', 'Mozilla/5.0')})
            with urlopen(request, timeout=25) as response:
                self.asset_cache[url] = (response.status, response.headers.get('Content-Type', 'application/octet-stream'), response.read())
        status, content_type, body = self.asset_cache[url]
        route.fulfill(status=status, body=body, headers={'content-type': content_type, 'access-control-allow-origin': '*'})

    def tearDown(self):
        self.context.close()
        self.assertEqual(self.errors, [], 'Uncaught JavaScript exceptions')
        self.assertEqual(self.failures, [], 'Failed resource requests')

    def visit(self, name='index.html'):
        response = self.page.goto(self.base + name, wait_until='networkidle')
        self.assertEqual(response.status, 200)
        self.page.wait_for_function('!!window.tailwind')
        self.page.evaluate('document.fonts.ready')

    def test_build_reproduces_generated_files(self):
        outputs = PAGES[1:] + ['assets/search-index.js']
        with tempfile.TemporaryDirectory(prefix='kronos-build-') as directory:
            target = Path(directory)
            for folder in ['tools', 'content', 'assets']:
                shutil.copytree(ROOT / folder, target / folder)
            shutil.copy2(ROOT / 'index.html', target / 'index.html')
            for _ in range(2):
                subprocess.run([sys.executable, 'tools/build.py'], cwd=target, check=True, capture_output=True)
                for name in outputs:
                    self.assertEqual((target / name).read_bytes(), (ROOT / name).read_bytes(), name)

    def test_pages_search_targets_and_images(self):
        self.visit()
        index = self.page.evaluate('window.KRONOS_INDEX')
        self.assertEqual(len(index), 100)
        for name in PAGES:
            with self.subTest(page=name):
                self.visit(name)
                self.assertEqual(self.page.locator('h1').count(), 1)
                missing = self.page.evaluate('(entries) => entries.filter(e => !document.getElementById(e.id)).map(e => e.id)', [e for e in index if e['page'] == name])
                self.assertEqual(missing, [])
        images = sorted((ROOT / 'assets/img').glob('*.webp'))
        self.assertEqual(len(images), 19)
        dimensions = self.page.evaluate('''async urls => Promise.all(urls.map(async url => {
          const image = new Image(); image.src = url; await image.decode();
          return [image.naturalWidth, image.naturalHeight];
        }))''', [self.base + 'assets/img/' + p.name for p in images])
        for image, size in zip(images, dimensions):
            expected = [1600, 600] if image.stem == 'hero' else [1200, 500] if image.stem.startswith('step-') else [800, 450] if image.stem.startswith('adv-') else [640, 360]
            self.assertEqual(size, expected, image.name)

    def test_main_tabs_keyboard_and_hidden_panels(self):
        self.visit()
        expect(self.page.locator('#step-2')).to_be_hidden()
        self.assertIn('step-1.webp', self.page.locator('#step-1 .step-intro').evaluate('(el)=>getComputedStyle(el).backgroundImage'))
        self.page.locator('#tab-1').focus()
        for n in range(2, 7):
            self.page.keyboard.press('ArrowRight')
            expect(self.page.locator(f'#tab-{n}')).to_be_focused()
            expect(self.page.locator(f'#step-{n}')).to_be_visible()
            self.assertIn(f'step-{n}.webp', self.page.locator(f'#step-{n} .step-intro').evaluate('(el)=>getComputedStyle(el).backgroundImage'))
            self.assertEqual(self.page.locator('.tab-panel:not(.hidden)').count(), 1)
        self.page.keyboard.press('Home')
        expect(self.page.locator('#tab-1')).to_be_focused()
        self.page.keyboard.press('End')
        expect(self.page.locator('#tab-6')).to_be_focused()
        self.assertEqual(self.page.locator('.tab-btn[tabindex="0"]').count(), 1)

    def test_write_keyboard_count_preservation_and_reset(self):
        self.visit()
        self.page.locator('#write-list input').first.check()
        expect(self.page.locator('#write-count')).to_have_text('1 / 8')
        self.page.locator('#write-tab-prog').focus()
        self.page.keyboard.press('ArrowRight')
        expect(self.page.locator('#write-tab-setlist')).to_be_focused()
        expect(self.page.locator('#write-count')).to_have_text('0 / 6')
        expect(self.page.locator('#write-panel')).to_have_attribute('aria-labelledby', 'write-tab-setlist')
        self.page.keyboard.press('End')
        expect(self.page.locator('#write-count')).to_have_text('0 / 4')
        self.page.keyboard.press('Home')
        expect(self.page.locator('#write-count')).to_have_text('1 / 8')
        self.page.locator('#write-reset').click()
        expect(self.page.locator('#write-count')).to_have_text('0 / 8')

    def test_engine_filters_and_art(self):
        self.visit('index.html#step-2')
        expect(self.page.locator('#engine-grid article')).to_have_count(9)
        expect(self.page.locator('#engine-grid img')).to_have_count(9)
        expect(self.page.locator('#engine-SGX-2 img')).to_have_attribute('src', 'assets/img/engine-sgx2.webp')
        self.page.locator('#engine-filters [data-f="piano"]').click()
        expect(self.page.locator('#engine-grid article')).to_have_count(2)
        self.page.locator('.pick[data-engine="CX-3"]').click()
        expect(self.page.locator('#engine-grid article')).to_have_count(9)
        expect(self.page.locator('#engine-CX-3')).to_be_visible()

    def test_search_empty_normalization_and_cross_page_links(self):
        for name in ['index.html', 'advanced.html']:
            self.visit(name)
            self.page.locator('#search').fill('___')
            expect(self.page.locator('#search-results [role="option"]')).to_have_count(0)
            expect(self.page.locator('#search-results')).to_contain_text('못 찾았어요')
            self.page.locator('#search').fill('화면 터치 보정')
            self.page.locator('#search').press('Enter')
            expect(self.page.locator('#tab-6')).to_have_attribute('aria-selected', 'true')
            expect(self.page.locator('#faq-touch')).to_have_attribute('open', '')
        expect(self.page).to_have_url(re.compile(r'index\.html#faq-touch$'))
        self.visit('advanced.html')
        self.page.locator('#search').fill('KSC Settings')
        self.page.locator('#search').press('Enter')
        expect(self.page).to_have_url(re.compile(r'index\.html#faq-factory$'))
        expect(self.page.locator('#faq-factory')).to_have_attribute('open', '')

    def test_vector_keyboard_and_pointer_share_coordinates(self):
        self.visit('sound-editing.html#vector')
        x, y = self.page.locator('#vec-x'), self.page.locator('#vec-y')
        x.focus()
        self.page.keyboard.press('ArrowRight')
        y.focus()
        self.page.keyboard.press('ArrowUp')
        expect(self.page.locator('#vec-read')).to_have_text('X 1 · Y 1')
        self.page.keyboard.press('End')
        expect(y).to_have_value('64')
        pad = self.page.locator('#vec-pad')
        box = pad.bounding_box()
        pad.click(position={'x': box['width'] * .75, 'y': box['height'] * .25})
        self.assertAlmostEqual(int(x.input_value()), 32, delta=1)
        self.assertAlmostEqual(int(y.input_value()), 32, delta=1)

    def test_advanced_engine_keyboard_and_deep_link(self):
        self.visit('sound-editing.html#eng-mod7')
        expect(self.page.locator('#eng-mod7')).to_be_visible()
        self.page.locator('#eng-tab-mod7').focus()
        self.page.keyboard.press('Home')
        expect(self.page.locator('#eng-tab-sgx2')).to_be_focused()
        expect(self.page.locator('#eng-sgx2')).to_be_visible()
        self.page.keyboard.press('ArrowRight')
        expect(self.page.locator('#eng-ep1')).to_be_visible()
        expect(self.page.locator('#eng-ep1')).to_have_attribute('aria-labelledby', 'eng-tab-ep1')
        expect(self.page.locator('#eng-sgx2')).to_be_hidden()
        self.page.keyboard.press('End')
        expect(self.page.locator('#eng-tab-str1')).to_be_focused()
        self.assertEqual(self.page.locator('#eng-tabs [tabindex="0"]').count(), 1)

    def test_effects_parallel_routes(self):
        self.visit('effects.html#fx-routing')
        for bus in ['lr', 'ifx', 'off', 'indiv']:
            self.page.locator(f'#bus-opts [data-b="{bus}"]').click()
            self.assertEqual(self.page.locator('[data-n="ifx"]').evaluate('(el)=>el.classList.contains("dim")'), bus != 'ifx')
            self.assertEqual(self.page.locator('[data-n="mfx"]').evaluate('(el)=>el.classList.contains("dim")'), bus == 'indiv')
            self.assertEqual(self.page.locator('[data-n="mix"]').evaluate('(el)=>el.classList.contains("dim")'), bus == 'indiv')
        expect(self.page.locator('#bus-desc')).to_contain_text('INDIVIDUAL')
        self.assertLess(self.page.locator('[data-n="mix"]').bounding_box()['y'], self.page.locator('[data-n="mfx"]').bounding_box()['y'])

    def test_existing_simulators_and_restore_instructions(self):
        self.visit('index.html#step-3')
        self.page.locator('#ls-split').click()
        expect(self.page.locator('#ls-desc')).to_contain_text('Quick Split')
        self.page.locator('#tab-4').click()
        self.page.locator('#k-on').click()
        self.page.locator('#k-latch').click()
        self.page.wait_for_function('document.querySelectorAll("#k-bars .bar.on").length > 0')
        self.page.locator('#k-on').click()
        expect(self.page.locator('#k-bars .bar.on')).to_have_count(0)
        self.page.locator('#tab-5').click()
        self.page.locator('#imp-types [data-k="sf2"]').click()
        expect(self.page.locator('#imp-route')).to_contain_text('Append')
        self.page.locator('#tab-6').click()
        expect(self.page.locator('#faq-factory')).to_contain_text('KSC Settings')
        expect(self.page.locator('#faq-factory')).to_contain_text('PRELOAD.KSC')
        self.visit('connect-setup.html')
        self.page.locator('#jacks .jack').first.click()
        self.assertTrue(self.page.locator('#jack-info h3').inner_text())
        self.page.locator('#lc-opts [data-l="on"]').click()
        expect(self.page.locator('#lc-desc')).to_contain_text('두 번')

    def test_mobile_pages_do_not_overflow(self):
        for width in [360, 390, 768]:
            self.page.set_viewport_size({'width': width, 'height': 900})
            for name in PAGES:
                with self.subTest(width=width, page=name):
                    self.visit(name)
                    self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'), width + 1)
                    if name == 'index.html':
                        for n in range(1, 7):
                            self.page.locator(f'#tab-{n}').click()
                            self.assertLessEqual(self.page.evaluate('document.documentElement.scrollWidth'), width + 1, f'step {n}')


if __name__ == '__main__':
    if FETCH_ASSETS:
        print('CDN transport: urllib HTTPS with certificate verification; no browser trust changes.', flush=True)
    unittest.main(verbosity=2)
