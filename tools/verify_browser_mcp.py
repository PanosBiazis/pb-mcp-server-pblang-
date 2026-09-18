"""Real local lifecycle acceptance for a pinned isolated-browser MCP package."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import select
import subprocess
import sys
import time
import unittest

CONFIG = None


def active(pid):
    try:
        return (Path('/proc') / str(pid) / 'stat').read_text().split(') ', 1)[1][0] != 'Z'
    except FileNotFoundError:
        return False


class BrowserMCPTests(unittest.TestCase):
    def launch(self, deadline=None):
        root, pin, engine, epin = CONFIG
        args = [str(root / 'transport/browser_guard.py'), '--enable-isolated-browser', pin, str(engine), epin]
        if deadline is None:
            command = ['/usr/bin/python3', '-I', '-B', *args]
        else:
            source = ("import importlib.util,sys;"
                f"s=importlib.util.spec_from_file_location('g',{args[0]!r});g=importlib.util.module_from_spec(s);s.loader.exec_module(g);"
                f"g.G.REQUEST_SECONDS={deadline!r};sys.argv={args!r};sys.exit(g.main())")
            command = ['/usr/bin/python3', '-I', '-B', '-c', source]
        command = ['/usr/bin/env', '-i', '--chdir=' + str(root), '/usr/bin/prlimit', '--as=536870912:unlimited', '--nofile=64:1024', '--core=0', '--', *command]
        p = subprocess.Popen(command, cwd=root, env={}, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        self.addCleanup(self.finish, p)
        self.send(p, {'jsonrpc': '2.0', 'id': 1, 'method': 'initialize', 'params': {'protocolVersion': '2025-06-18'}})
        self.assertIn('result', self.read(p))
        return p

    def finish(self, p):
        if p.poll() is None:
            p.terminate()
        try:
            out, err = p.communicate(timeout=8)
        except subprocess.TimeoutExpired:
            p.kill(); out, err = p.communicate(timeout=5)
            self.fail('browser guard cleanup deadline')
        self.assertEqual(err, b'', 'unexpected guard diagnostics')

    def send(self, p, message):
        p.stdin.write(json.dumps(message).encode() + b'\n'); p.stdin.flush()

    def read(self, p):
        self.assertTrue(select.select([p.stdout], [], [], 8)[0], 'MCP reply deadline')
        raw = p.stdout.readline(4194305)
        self.assertTrue(raw.endswith(b'\n') and len(raw) <= 4194304)
        reply = json.loads(raw); self.assertNotIn('kind', reply)
        return reply

    def call(self, p, identifier=2, html='<button>Before</button>', javascript=False):
        self.send(p, {'jsonrpc': '2.0', 'id': identifier, 'method': 'tools/call', 'params': {'name': 'browser_inspect_html',
            'arguments': {'html': html, 'javascript': javascript}}})

    def scope(self, p):
        until = time.monotonic() + 4
        while time.monotonic() < until:
            children = set()
            for task in Path(f'/proc/{p.pid}/task').glob('*/children'):
                try: children.update(task.read_text().split())
                except FileNotFoundError: pass
            for pid in children:
                try: group = Path(f'/proc/{pid}/cgroup').read_text().strip().split('::', 1)[1]
                except (FileNotFoundError, IndexError): continue
                if re.fullmatch(r'pb-mcp-browser-[0-9a-f]{32}\.scope', group.rsplit('/', 1)[-1]):
                    path = Path('/sys/fs/cgroup') / group.lstrip('/')
                    try: pids = list(map(int, (path / 'cgroup.procs').read_text().split()))
                    except FileNotFoundError: continue
                    if len(pids) >= 3:
                        return path, pids
            time.sleep(.01)
        self.fail('owned live browser scope not observed')

    def empty(self, scope, pids):
        until = time.monotonic() + 6
        while time.monotonic() < until:
            try: population = (scope / 'cgroup.events').read_text()
            except FileNotFoundError: population = 'populated 0'
            if 'populated 0' in population and not any(active(pid) for pid in pids):
                return
            time.sleep(.02)
        self.fail('owned browser scope remained populated')

    def hang(self, p):
        self.call(p, html='<script>while(true){}</script>', javascript=True)
        return self.scope(p)

    def test_catalog_and_default_script_policy(self):
        p = self.launch()
        self.send(p, {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/list'})
        tools = self.read(p)['result']['tools']
        self.assertEqual([t['name'] for t in tools], ['browser_inspect_html'])
        html = "<button id='b'>Before</button><input type='password' value='PRIVATE_FORM_VALUE'><script>document.getElementById('b').textContent='After'</script>"
        for identifier, js, expected in [(3, False, 'Before'), (4, True, 'After')]:
            self.call(p, identifier, html, js)
            response = self.read(p)['result']; self.assertFalse(response['isError'])
            result = response['structuredContent']
            self.assertTrue(result['target_closed'])
            self.assertEqual([n['name'] for n in result['nodes'] if n['role'] == 'button'], [expected])
            self.assertNotIn('PRIVATE_FORM_VALUE', json.dumps(result))
            self.assertNotIn('screenshot', result)
            self.assertEqual([c['type'] for c in response['content']], ['text'])

    def workers(self, p):
        children = set()
        for task in Path(f'/proc/{p.pid}/task').glob('*/children'):
            try: children.update(task.read_text().split())
            except FileNotFoundError: pass
        workers = []
        for pid in children:
            try:
                if Path(os.readlink(f'/proc/{pid}/exe')).name == 'pblang': workers.append(int(pid))
            except FileNotFoundError: pass
        return workers

    def test_cancel_during_png_validation(self):
        p = self.launch()
        self.send(p, {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/call', 'params': {
            'name': 'browser_inspect_html', 'arguments': {'html': '<body style="background:#124080">Image</body>',
            'width': 1920, 'height': 1080, 'screenshot': True}}})
        scope, pids = self.scope(p)
        until = time.monotonic() + 5
        observed = False
        while time.monotonic() < until:
            for pid in self.workers(p):
                try:
                    fields = dict(line.split(':', 1) for line in Path(f'/proc/{pid}/status').read_text().splitlines() if ':' in line)
                    if int(fields['VmRSS'].split()[0]) > 100000: observed = True
                except (FileNotFoundError, KeyError): pass
            if observed: break
            time.sleep(.01)
        self.assertTrue(observed, 'PNG validation allocation not observed')
        self.send(p, {'jsonrpc': '2.0', 'method': 'notifications/cancelled', 'params': {'requestId': 2}})
        self.empty(scope, pids)
        self.send(p, {'jsonrpc': '2.0', 'id': 3, 'method': 'ping'})
        self.assertEqual(self.read(p)['id'], 3)
        self.call(p, 4); self.assertFalse(self.read(p)['result']['isError'])

    def test_viewport_screenshot_and_pixel_content(self):
        import base64
        import io
        from PIL import Image
        p = self.launch()
        html = "<style>html,body{margin:0;background:#124080;color:white}h1{padding:20px}</style><h1>PB-MCP Preview</h1>"
        for identifier, width, height in [(2, 640, 360), (3, 1920, 1080)]:
            self.send(p, {'jsonrpc': '2.0', 'id': identifier, 'method': 'tools/call', 'params': {
                'name': 'browser_inspect_html', 'arguments': {'html': html, 'width': width, 'height': height, 'screenshot': True}}})
            result = self.read(p)['result']; self.assertFalse(result['isError'])
            self.assertEqual([c['type'] for c in result['content']], ['text', 'image'])
            image = result['content'][1]; self.assertEqual(image['mimeType'], 'image/png')
            metadata = result['structuredContent']['screenshot']
            self.assertTrue(metadata['contains_visible_page_content'])
            self.assertNotIn('image_data', result['structuredContent'])
            self.assertNotIn(image['data'], result['content'][0]['text'])
            data = base64.b64decode(image['data'], validate=True)
            self.assertEqual(len(data), metadata['bytes']); self.assertLessEqual(len(data), 1048576)
            decoded = Image.open(io.BytesIO(data)); decoded.load()
            self.assertEqual(decoded.size, (width, height))
            self.assertEqual(decoded.convert('RGB').getpixel((0, 0)), (18, 64, 128))
            self.assertEqual(self.workers(p), [], 'image worker should release its allocator before success')

    def test_invalid_arguments_then_valid(self):
        p = self.launch()
        self.send(p, {'jsonrpc': '2.0', 'id': 2, 'method': 'tools/call', 'params': {'name': 'browser_inspect_html',
            'arguments': {'html': '<p>fixture</p>', 'url': 'https://localhost/'}}})
        self.assertTrue(self.read(p)['result']['isError'])
        self.call(p, 3); self.assertFalse(self.read(p)['result']['isError'])

    def test_cancellation_and_next_request(self):
        p = self.launch(); scope, pids = self.hang(p)
        self.send(p, {'jsonrpc': '2.0', 'method': 'notifications/cancelled', 'params': {'requestId': 2}})
        self.empty(scope, pids)
        self.send(p, {'jsonrpc': '2.0', 'id': 3, 'method': 'ping'})
        self.assertEqual(self.read(p)['id'], 3)
        self.call(p, 4); self.assertFalse(self.read(p)['result']['isError'])

    def test_immediate_cancellation(self):
        p = self.launch()
        self.call(p, 2, '<script>while(true){}</script>', True)
        self.send(p, {'jsonrpc': '2.0', 'method': 'notifications/cancelled', 'params': {'requestId': 2}})
        self.send(p, {'jsonrpc': '2.0', 'id': 3, 'method': 'ping'})
        self.assertEqual(self.read(p)['id'], 3)
        self.call(p, 4); self.assertFalse(self.read(p)['result']['isError'])

    def test_deadline(self):
        p = self.launch(deadline=1.5); scope, pids = self.hang(p)
        self.assertIn('error', self.read(p)); self.empty(scope, pids)

    def test_disconnect(self):
        p = self.launch(); scope, pids = self.hang(p)
        p.stdin.close(); p.stdin = None; p.wait(timeout=8); self.empty(scope, pids)

    def test_sigterm(self):
        p = self.launch(); scope, pids = self.hang(p)
        p.terminate(); p.wait(timeout=8); self.empty(scope, pids)

    def test_sigkill(self):
        p = self.launch(); scope, pids = self.hang(p)
        p.kill(); p.wait(timeout=8); self.empty(scope, pids)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(); parser.add_argument('release'); parser.add_argument('engine')
    args = parser.parse_args(); root = Path(args.release).absolute(); engine = Path(args.engine).absolute()
    CONFIG = (root, hashlib.sha256((root / 'SHA256.json').read_bytes()).hexdigest(), engine,
              hashlib.sha256((engine / 'ENGINE.json').read_bytes()).hexdigest())
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(BrowserMCPTests)
    result = unittest.TextTestRunner(verbosity=2).run(suite)
    sys.exit(0 if result.wasSuccessful() else 1)
