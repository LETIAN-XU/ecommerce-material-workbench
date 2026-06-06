from __future__ import annotations

import json
from http.client import HTTPConnection
import threading
import unittest

from minimax_proxy import create_server


class ServerTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.server = create_server('127.0.0.1', 0)
        cls.port = cls.server.server_address[1]
        cls.thread = threading.Thread(target=cls.server.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls) -> None:
        cls.server.shutdown()
        cls.server.server_close()
        cls.thread.join(timeout=2)

    def request(self, method: str, path: str, body: bytes | None = None):
        connection = HTTPConnection('127.0.0.1', self.port, timeout=2)
        connection.request(
            method,
            path,
            body=body,
            headers={'Content-Type': 'application/json'} if body is not None else {},
        )
        response = connection.getresponse()
        payload = response.read()
        connection.close()
        return response.status, payload

    def test_home_page_is_served(self) -> None:
        status, body = self.request('GET', '/')
        html = body.decode('utf-8')
        self.assertEqual(status, 200)
        self.assertIn('电商素材工作台', html)
        self.assertIn('一键生成素材', html)

    def test_health_endpoint(self) -> None:
        status, body = self.request('GET', '/health')
        data = json.loads(body.decode('utf-8'))
        self.assertEqual(status, 200)
        self.assertTrue(data['ok'])
        self.assertIn('apiKeyConfigured', data)
        self.assertIn('openaiInstalled', data)

    def test_unknown_post_returns_404(self) -> None:
        status, _ = self.request('POST', '/unknown', b'{}')
        self.assertEqual(status, 404)

    def test_empty_prompt_returns_400(self) -> None:
        status, body = self.request('POST', '/generate', b'{"prompt": "  "}')
        self.assertEqual(status, 400)
        payload = json.loads(body.decode('utf-8'))
        self.assertEqual(payload['error']['code'], 'InvalidRequest')

    def test_invalid_json_returns_400(self) -> None:
        status, _ = self.request('POST', '/generate', b'not-json')
        self.assertEqual(status, 400)

    def test_missing_dependency_or_key_is_explained(self) -> None:
        status, body = self.request(
            'POST',
            '/generate',
            json.dumps({'prompt': '商品主图'}).encode('utf-8'),
        )
        self.assertEqual(status, 500)
        payload = json.loads(body.decode('utf-8'))
        self.assertEqual(payload['error']['code'], 'GenerationError')
        self.assertTrue(
            'openai' in payload['error']['message']
            or 'API Key' in payload['error']['message']
        )


if __name__ == '__main__':
    unittest.main()
