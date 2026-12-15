"""Exercise real HTTP connections without contacting external services."""

import os
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from unittest.mock import patch

import speedtest


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, body):
        self.send_response(200)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        if self.path.startswith('/latency.txt?'):
            self.reply(b'test=test')
        elif self.path.startswith('/random350x350.jpg?'):
            self.reply(b'x' * 32768)
        else:
            self.send_error(404)

    def do_POST(self):
        self.connection.settimeout(2)
        size = int(self.headers['Content-Length'])
        body = self.rfile.read(size)
        self.reply(b'size=%d' % len(body))


class LoopbackTests(unittest.TestCase):
    @patch.dict(os.environ, {'no_proxy': '127.0.0.1'})
    def test_round_trip(self):
        with ThreadingHTTPServer(('127.0.0.1', 0), Handler) as server:
            thread = threading.Thread(target=server.serve_forever,
                                      kwargs={'poll_interval': 0.02})
            thread.start()
            try:
                self.check_transfers(server.server_port)
            finally:
                server.shutdown()
                thread.join()

    def check_transfers(self, port):
        config = {
            'client': {},
            'sizes': {'download': [350], 'upload': [65536]},
            'counts': {'download': 3, 'upload': 2},
            'threads': {'download': 2, 'upload': 2},
            'length': {'download': 5, 'upload': 5},
            'upload_max': 2,
        }
        with patch.object(speedtest.Speedtest, 'get_config'):
            client = speedtest.Speedtest(config=config, timeout=2)
        url = 'http://127.0.0.1:%d/upload.php' % port
        client.get_best_server([{'url': url}])
        self.assertGreater(client.download(), 0)
        self.assertEqual(client.results.bytes_received, 3 * 32768)
        self.assertGreater(client.upload(), 0)
        self.assertEqual(client.results.bytes_sent, 2 * 65536)
        self.assertTrue(client.results.timestamp.endswith('Z'))
