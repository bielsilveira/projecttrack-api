import tempfile
import unittest
from pathlib import Path
from app import create_app


class Tests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name) / "test.db"
        self.client = create_app(self.path).test_client()
        self.data = dict(title="Teste", deadline="2020-01-01", priority="Alta", status="Planejado")

    def test_validation(self):
        for invalid in [{}, [], [self.data], dict(self.data, title="   "),
                        dict(self.data, deadline="2025-02-29"), dict(self.data, priority="X")]:
            self.assertEqual(self.client.post("/projects/", json=invalid).status_code, 400)

    def test_persistence(self):
        self.assertEqual(self.client.post("/projects/", json=self.data).status_code, 201)
        c = create_app(self.path).test_client()
        self.assertEqual(c.get("/projects/1").json, dict(self.data, id=1))
        self.assertEqual(c.get("/projects/").json, [dict(self.data, id=1)])
        self.assertEqual(c.get("/projects/summary").json, dict(total=1, done=0, late=1))
        self.assertEqual(c.put("/projects/1", json=dict(self.data, status="Concluído")).status_code, 200)
        self.assertEqual(c.get("/projects/summary").json, dict(total=1, done=1, late=0))
        self.assertEqual(c.get("/projects/focus").json, [])
        self.assertEqual(c.delete("/projects/1").status_code, 204)
        self.assertEqual(c.get("/projects/1").status_code, 404)
        self.assertEqual(c.put("/projects/1", json=self.data).status_code, 404)
        self.assertEqual(c.delete("/projects/1").status_code, 404)

    def test_focus(self):
        for priority in ["Baixa", "Média", "Alta", "Alta"]:
            self.client.post("/projects/", json=dict(self.data, priority=priority))
        self.assertEqual([p["id"] for p in self.client.get("/projects/focus").json], [3, 4, 2])

