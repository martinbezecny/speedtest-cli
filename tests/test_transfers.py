import io
import threading
import timeit
import unittest
from unittest.mock import Mock, patch

import speedtest


class TransferTests(unittest.TestCase):
    def setUp(self):
        self.client = speedtest.Speedtest.__new__(speedtest.Speedtest)
        self.client._best = {'url': 'https://example.org/upload.php'}
        self.client._opener = Mock()
        self.client._secure = True
        self.client._shutdown_event = threading.Event()
        self.client.results = Mock()
        self.client.config = {
            'sizes': {'download': [350], 'upload': [65536]},
            'counts': {'download': 3, 'upload': 1},
            'threads': {'download': 2, 'upload': 2},
            'length': {'download': 5, 'upload': 5},
            'upload_max': 1,
        }

    def test_exact_upload_length(self):
        for size in (32768, 65536, 131072, 262144, 524288, 1048576, 7340032):
            with self.subTest(size=size):
                start = timeit.default_timer()
                data = speedtest.HTTPUploaderData(size, start, 5)
                self.assertEqual(len(data.read(size + 1)), size)

    def test_failed_upload_does_not_count_buffered_bytes(self):
        def fail(request):
            request.data.read(1024)
            raise OSError('reset')

        self.client._opener.open.side_effect = fail
        with self.assertRaisesRegex(speedtest.SpeedtestTransferError, 'Upload'):
            self.client.upload()
        self.assertEqual(self.client.results.bytes_sent, 0)

    def test_acknowledged_upload(self):
        def accept(request):
            request.data.read(65536)
            return io.BytesIO(b'size=65536')

        self.client._opener.open.side_effect = accept
        self.client.upload(pre_allocate=False)
        self.assertEqual(self.client.results.bytes_sent, 65536)

    def test_pre_cancelled(self):
        self.client._shutdown_event.set()
        self.client.download()
        self.client.upload()
        self.client._opener.open.assert_not_called()

    def test_cancel_during_download(self):
        def cancel(request):
            self.client._shutdown_event.set()
            return io.BytesIO(b'data')

        self.client._opener.open.side_effect = cancel
        self.client.download(threads=1)
        self.assertEqual(self.client._opener.open.call_count, 1)

    def test_parallel_downloads(self):
        barrier = threading.Barrier(2, timeout=2)
        self.client.config['counts']['download'] = 4

        def download(request):
            barrier.wait()
            return io.BytesIO(b'data')

        self.client._opener.open.side_effect = download
        self.client.download()
        self.assertEqual(self.client.results.bytes_received, 16)

    @patch('speedtest.signal.signal')
    @patch('speedtest.Speedtest')
    def test_cli_wires_shutdown_event(self, factory, register):
        factory.side_effect = speedtest.ConfigRetrievalError('offline')
        argv = ['speedtest', '--simple']
        with patch('sys.argv', argv), patch('speedtest.printer'):
            with self.assertRaises(speedtest.SpeedtestCLIError):
                speedtest.shell()
            with self.assertRaises(SystemExit):
                register.call_args.args[1](None, None)
        self.assertTrue(factory.call_args.kwargs['shutdown_event'].is_set())

    def test_partial_acknowledgement(self):
        def accept(request):
            request.data.read(65536)
            return io.BytesIO(b'size=1024')

        self.client._opener.open.side_effect = accept
        self.client.upload()
        self.assertEqual(self.client.results.bytes_sent, 1024)

    def test_worker_failure_is_propagated(self):
        self.client._opener.open.side_effect = RuntimeError('worker failed')
        with self.assertRaisesRegex(RuntimeError, 'worker failed'):
            self.client.download()

    @patch('speedtest.HTTPDownloader.start',
           side_effect=RuntimeError('start failed'))
    def test_thread_start_failure(self, start):
        with self.assertRaisesRegex(RuntimeError, 'start failed'):
            self.client.download()

    def test_callback_failure_is_propagated(self):
        self.client._opener.open.return_value = io.BytesIO(b'data')
        with self.assertRaisesRegex(RuntimeError, 'callback failed'):
            callback = Mock(side_effect=RuntimeError('callback failed'))
            self.client.download(callback=callback)

    def test_upload_max_larger_than_request_count(self):
        self.client.config['upload_max'] = 5
        self.client._opener.open.return_value = io.BytesIO(b'size=0')
        with self.assertRaises(speedtest.SpeedtestTransferError):
            self.client.upload()
        self.assertEqual(self.client._opener.open.call_count, 1)

    def test_zero_duration(self):
        self.client.config['length']['download'] = 0
        self.assertEqual(self.client.download(), 0)
        self.client._opener.open.assert_not_called()

    def test_no_download_data(self):
        self.client._opener.open.side_effect = OSError('offline')
        with self.assertRaisesRegex(speedtest.SpeedtestTransferError,
                                    'Download'):
            self.client.download()
        self.assertEqual(self.client.results.bytes_received, 0)

    def test_partial_download_success(self):
        self.client._opener.open.side_effect = [
            OSError('offline'), io.BytesIO(b'data'), OSError('reset')]
        self.assertGreater(self.client.download(threads=1), 0)
        self.assertEqual(self.client.results.bytes_received, 4)
