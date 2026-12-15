"""Regression tests for configuration errors and command exit codes."""

import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

import speedtest


SCRIPT = Path(__file__).resolve().parents[1] / 'speedtest.py'
CONFIG = b"""<settings>
  <server-config ignoreids="1,2," threadcount="4"/>
  <download threadsperurl="2" testlength="10"/>
  <upload ratio="1" maxchunkcount="7" threads="2" testlength="10"/>
  <client lat="50.1" lon="14.4" ip="192.0.2.1" isp="Example"/>
</settings>"""


class ConfigTests(unittest.TestCase):
    def setUp(self):
        self.client = speedtest.Speedtest.__new__(speedtest.Speedtest)
        self.client.config = {}
        self.client._secure = True
        self.client._opener = Mock()
        self.response = self.client._opener.open.return_value
        self.response.code = 200

    def read(self, body):
        self.response.read.side_effect = [body, b'']
        return self.client.get_config()

    def test_valid_config(self):
        config = self.read(CONFIG)
        self.assertEqual(config['ignore_servers'], [1, 2])
        self.assertEqual(config['threads'], {'download': 8, 'upload': 2})
        self.assertEqual(self.client.lat_lon, (50.1, 14.4))

    def test_invalid_config(self):
        for body in (b'<html/>', b'<broken', b'',
                     CONFIG.replace(b'lat="50.1"', b'lat="nan"'),
                     CONFIG.replace(b'lon="14.4"', b''),
                     CONFIG.replace(b'ratio="1"', b'ratio="8"'),
                     CONFIG.replace(b'threadcount="4"', b'threadcount="x"'),
                     CONFIG.replace(b'testlength="10"', b'testlength="0"')):
            with self.subTest(body=body):
                with self.assertRaises(speedtest.SpeedtestConfigError):
                    self.read(body)
                self.assertEqual(self.client.config, {})

    def test_read_failure_closes_response(self):
        self.response.read.side_effect = OSError('reset')
        with self.assertRaises(speedtest.ConfigRetrievalError):
            self.client.get_config()
        self.response.close.assert_called()

    def test_bad_http_status(self):
        self.response.code = 503
        with self.assertRaises(speedtest.ConfigRetrievalError):
            self.read(b'')


class CliTests(unittest.TestCase):
    def cli(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *args],
                              capture_output=True, text=True, timeout=10)

    def test_bad_argument_status(self):
        result = self.cli('--timeout', 'nope')
        self.assertEqual(result.returncode, 2)
        self.assertIn('--timeout', result.stderr)

    def test_help_and_version(self):
        for flag in ('--help', '--version'):
            self.assertEqual(self.cli(flag).returncode, 0)

    @patch('speedtest.shell')
    def test_transfer_error_status(self, shell):
        shell.side_effect = speedtest.SpeedtestTransferError('Download failed')
        with self.assertRaises(SystemExit) as caught:
            speedtest.main()
        self.assertEqual(caught.exception.code, 'ERROR: Download failed')
