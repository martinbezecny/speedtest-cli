import unittest
from unittest.mock import Mock, patch

import speedtest


class ServerTests(unittest.TestCase):
    def setUp(self):
        self.client = speedtest.Speedtest.__new__(speedtest.Speedtest)
        self.client.servers = {}
        self.client.closest = []
        self.client._best = {}
        self.client._source_address = None
        self.client._timeout = 2.5
        self.client._secure = True
        self.client._opener = Mock()
        self.client.config = {'threads': {'download': 2}}
        self.client.results = Mock()
        self.server = {'url': 'https://example.org/upload.php'}

    def test_repeated_lookup(self):
        self.client.servers = {1: [self.server]}
        self.client.get_closest_servers()
        self.assertEqual(self.client.get_closest_servers(), [self.server])

    def test_list_unreachable(self):
        self.client._opener.open.side_effect = OSError('offline')
        with self.assertRaises(speedtest.ServersRetrievalError):
            self.client.get_servers()

    @patch('speedtest.SpeedtestHTTPSConnection')
    def test_all_failed(self, connection):
        conn = connection.return_value
        conn.request.side_effect = OSError('offline')
        with self.assertRaises(speedtest.SpeedtestBestServerFailure):
            self.client.get_best_server([self.server])
        self.assertEqual(conn.close.call_count, 3)

    @patch('speedtest.SpeedtestHTTPSConnection')
    def test_invalid_response(self, connection):
        connection.return_value.getresponse.return_value.status = 503
        with self.assertRaises(speedtest.SpeedtestBestServerFailure):
            self.client.get_best_server([self.server])

    @patch('speedtest.SpeedtestHTTPSConnection')
    def test_partial_success(self, connection):
        conn = connection.return_value
        response = conn.getresponse.return_value
        response.status = 200
        response.read.side_effect = [OSError('reset'), b'bad', b'test=test']
        with patch('speedtest.timeit.default_timer',
                   side_effect=[0, .1, 1, 1.1, 2, 2.04]):
            self.client.get_best_server([self.server])
        self.assertEqual(self.client.results.ping, 20)
        self.assertEqual(conn.close.call_count, 3)
        self.assertEqual(connection.call_args.kwargs['timeout'], 2.5)
        paths = {call.args[1] for call in conn.request.call_args_list}
        self.assertEqual(len(paths), 3)

    @patch('speedtest.signal.signal')
    @patch('speedtest.Speedtest')
    def test_exclude_only(self, factory, signal_handler):
        client = factory.return_value
        client.config = {'client': {'ip': '127.0.0.1', 'isp': 'test'}}
        client.get_servers.side_effect = speedtest.NoMatchedServers()
        with patch('sys.argv', ['speedtest', '--simple', '--exclude', '1']):
            with self.assertRaises(speedtest.SpeedtestCLIError):
                speedtest.shell()

    @patch('speedtest.SpeedtestHTTPSConnection')
    def test_prefer_consistent_server(self, connection):
        response = connection.return_value.getresponse.return_value
        response.status = 200
        response.read.side_effect = [b'bad', b'bad'] + [b'test=test'] * 4
        reliable = {'url': 'https://other.example.org/upload.php'}
        times = [0, .01, 1, 1.01, 2, 2.01, 3, 3.04, 4, 4.04, 5, 5.04]
        with patch('speedtest.timeit.default_timer', side_effect=times):
            best = self.client.get_best_server([self.server, reliable])
        self.assertIs(best, reliable)
        self.assertEqual(self.client.results.ping, 20)

    def test_fallback_after_malformed_list(self):
        self.client.config['ignore_servers'] = []
        self.client.lat_lon = (0, 0)
        self.client._best = self.server
        self.client.closest = [self.server]
        bad = Mock(code=200)
        bad.read.return_value = b'<broken'
        good = Mock(code=200)
        good.read.return_value = (
            b'<servers><server id="1" lat="0" lon="0" '
            b'url="https://example.org/upload.php"/></servers>')
        self.client._opener.open.side_effect = [bad, good]
        self.client.get_servers()
        self.assertEqual(self.client._best, {})
        self.assertEqual(self.client.get_closest_servers()[0]['id'], '1')
        bad.close.assert_called_once()
        good.close.assert_called_once()

    def test_secure_fallback_urls(self):
        self.client._opener.open.side_effect = OSError('offline')
        with self.assertRaises(speedtest.ServersRetrievalError):
            self.client.get_servers()
        calls = self.client._opener.open.call_args_list
        self.assertEqual(len(calls), 4)
        for call in calls:
            self.assertEqual(call.args[0].type, 'https')
