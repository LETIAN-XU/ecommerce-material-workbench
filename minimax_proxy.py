"""
Seedream AI 图片生成中转服务
运行方式: export ARK_API_KEY=你的密钥 && python minimax_proxy.py
然后在浏览器打开 http://localhost:5188
"""

from http.server import HTTPServer, SimpleHTTPRequestHandler
import json
import os
from pathlib import Path

try:
    from openai import OpenAI
except ImportError:
    OpenAI = None

# 配置 - Seedream(即梦) API
API_KEY = os.getenv('ARK_API_KEY') or os.getenv('SEEDREAM_API_KEY')
PORT = 5188
PROJECT_DIR = Path(__file__).resolve().parent

def create_client():
    if OpenAI is None:
        return None

    if not API_KEY:
        return None

    return OpenAI(
        base_url='https://ark.cn-beijing.volces.com/api/v3',
        api_key=API_KEY,
    )

client = create_client()

class CORSRequestHandler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(PROJECT_DIR), **kwargs)

    def do_GET(self):
        if self.path == '/':
            self.path = '/work1.html'
        elif self.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({
                'ok': True,
                'apiKeyConfigured': bool(API_KEY),
                'openaiInstalled': OpenAI is not None,
            }).encode())
            return

        return SimpleHTTPRequestHandler.do_GET(self)

    def end_headers(self):
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'POST, GET, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.send_header('Cache-Control', 'no-store')
        SimpleHTTPRequestHandler.end_headers(self)

    def do_OPTIONS(self):
        self.send_response(200)
        self.end_headers()

    def do_POST(self):
        if self.path != '/generate':
            self.send_error(404, 'Not Found')
            return

        try:
            content_length = int(self.headers.get('Content-Length', '0'))
        except ValueError:
            self._send_json_error(400, 'Content-Length 无效', 'InvalidRequest')
            return

        if content_length <= 0:
            self._send_json_error(400, '请求内容不能为空', 'InvalidRequest')
            return

        post_data = self.rfile.read(content_length)

        try:
            data = json.loads(post_data.decode('utf-8'))
            prompt = str(data.get('prompt', '')).strip()
            if not prompt:
                self._send_json_error(400, 'prompt 不能为空', 'InvalidRequest')
                return

            if client is None:
                if OpenAI is None:
                    raise RuntimeError('未安装 openai 依赖，请先运行 python3 -m pip install -r requirements.txt')
                raise RuntimeError('未配置 API Key，请先设置环境变量 ARK_API_KEY 或 SEEDREAM_API_KEY')

            print(f'[调试] 收到请求: {json.dumps(data, ensure_ascii=False)[:200]}...')

            response = client.images.generate(
                model=data.get('model', 'doubao-seedream-4-5-251128'),
                prompt=prompt,
                size='2K',
                response_format='url',
                extra_body={
                    'watermark': data.get('watermark', False),
                }
            )

            result = {'data': [{'url': response.data[0].url}]}
            print(f'[调试] 生成成功: {response.data[0].url[:50]}...')

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(result, ensure_ascii=False).encode('utf-8'))

        except (json.JSONDecodeError, UnicodeDecodeError):
            self._send_json_error(400, '请求必须是合法的 UTF-8 JSON', 'InvalidRequest')
        except Exception as e:
            print(f'[调试] 错误: {str(e)}')
            self._send_json_error(500, str(e), 'GenerationError')

    def _send_json_error(self, status, message, code):
        error_response = {'error': {'message': message, 'code': code}}
        self.send_response(status)
        self.send_header('Content-Type', 'application/json; charset=utf-8')
        self.end_headers()
        self.wfile.write(json.dumps(error_response, ensure_ascii=False).encode('utf-8'))

    def log_message(self, format, *args):
        print(f"[{self.log_date_time_string()}] {format % args}")

def create_server(host='localhost', port=PORT):
    return HTTPServer((host, port), CORSRequestHandler)


def run_server():
    server = create_server()
    print(f"""
========================================
  Seedream AI 图片生成中转服务已启动
  请在浏览器打开: http://localhost:{PORT}
  按 Ctrl+C 停止服务
========================================
    """)
    server.serve_forever()

if __name__ == '__main__':
    run_server()
