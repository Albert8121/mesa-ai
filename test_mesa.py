import io
import json
import tempfile
import threading
import unittest
from unittest.mock import patch
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import app


class MesaTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        db = patch.object(app, "DB", app.Path(temp.name) / "test.db")
        db.start()
        self.addCleanup(db.stop)
        app.init_db()
        server = app.ThreadingHTTPServer(("127.0.0.1", 0), app.Handler)
        self.url = f"http://127.0.0.1:{server.server_port}/api/"
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)

    def call(self, path="recipes", method="GET", body=None):
        raw = json.dumps(body).encode() if body is not None else None
        req = Request(self.url + path, raw, {"X-Mesa": "1"}, method=method)
        with urlopen(req) as response:
            return json.load(response)

    def test_recipes(self):
        recipe = dict(title="Sopa", category="Cena", ingredients="Caldo", steps="Calentar")
        self.call("recipes", "POST", recipe)
        app.init_db()
        path = "recipes/" + str(self.call()[0]["id"])
        recipe["title"] = "Sopa casera"
        self.call(path, "PUT", recipe)
        self.assertEqual(self.call()[0]["title"], "Sopa casera")
        self.call(path, "DELETE")
        self.assertEqual(len(self.call()), 4)
        with self.assertRaises(HTTPError) as error:
            self.call("recipes", "POST", dict(recipe, title=" "))
        self.assertEqual(error.exception.code, 400)

    def test_chat(self):
        message = {"recipe": 1, "messages": ["Hola", "Hola", "¿Cómo la preparo?"]}
        with patch("app.urlopen", return_value=io.BytesIO(b'{"message":{"content":"Prueba"}}')) as mock:
            self.assertEqual(self.call("chat", "POST", message)["answer"], "Prueba")
            payload = json.loads(mock.call_args.args[0].data)
            self.assertIn("Avena", payload["messages"][1]["content"])
            self.assertNotIn("Tacos", str(payload))
            self.assertEqual(payload["messages"][-2]["role"], "assistant")
        with patch("app.urlopen", side_effect=OSError):
            self.assertFalse(self.call("status")["ready"])
            with self.assertRaises(HTTPError) as error:
                self.call("chat", "POST", message)
            self.assertEqual(error.exception.code, 503)
