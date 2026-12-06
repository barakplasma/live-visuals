"""No network/model downloads or GPU required; launch the actual server."""
import asyncio
import base64
import io
import os
from pathlib import Path
import socket
import subprocess
import sys
import tempfile
import unittest
from aiohttp import ClientSession, ClientTimeout
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


class ServerSmoke(unittest.IsolatedAsyncioTestCase):
    async def test_http_websocket_png(self):
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = sock.getsockname()[1]
        env = dict(os.environ, LIVE_VISUALS_BACKEND="smoke", HOST="127.0.0.1",
                   PORT=str(port), PYTHONUNBUFFERED="1")
        url = f"http://127.0.0.1:{port}"
        with tempfile.TemporaryFile() as log:
            process = subprocess.Popen([sys.executable, "web_app.py"],
                       cwd=ROOT, env=env, stdout=log, stderr=log)
            try:
                async with ClientSession(timeout=ClientTimeout(total=5)) as session:
                    for _ in range(150):
                        if process.poll() is not None:
                            self.fail("server exited before startup")
                        try:
                            async with session.get(url + "/viewer") as response:
                                self.assertEqual(response.status, 200)
                                self.assertIn("Fullscreen", await response.text())
                            break
                        except OSError:
                            await asyncio.sleep(.2)
                    else:
                        self.fail("server did not start")
                    async with session.get(url + "/") as response:
                        self.assertEqual(response.status, 200)
                    async with session.post(url + "/visualize", json={"text": ""}) as response:
                        self.assertEqual(response.status, 400)
                    async with session.post(url + "/visualize", json={"text": "test"},
                                            headers={"Origin": "https://example.com"}) as response:
                        self.assertEqual(response.status, 403)
                    async with session.ws_connect(url + "/ws") as ws:
                        async with session.post(url + "/visualize",
                                                json={"text": "A blue planet and its moon"}) as response:
                            self.assertEqual(response.status, 202)
                        async with asyncio.timeout(30):
                            while True:
                                message = await ws.receive_json()
                                if message.get("type") == "visual":
                                    break
                        self.assertEqual(message["fmt"], "png")
                        self.assertEqual(message["subtitle"], "A blue planet and its moon")
                        with Image.open(io.BytesIO(base64.b64decode(message["b64"]))) as image:
                            self.assertEqual(image.size, (768, 432))
                            image.verify()
            finally:
                process.terminate()
                try:
                    process.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                log.seek(0)
                print(log.read().decode(errors="replace"))


if __name__ == "__main__":
    unittest.main()
