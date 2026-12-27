import unittest
from fastapi.testclient import TestClient
from src.api import app
from src.pipeline import cases,analyze,benchmark
class AppTests(unittest.TestCase):
    def test_ui(self):
        c=TestClient(app); self.assertEqual(c.get("/").status_code,200); self.assertEqual(c.get("/health").json()["status"],"ok")
    def test_verify(self):
        c=cases()[10];r=analyze(c);self.assertEqual(r["cause"],c["expected"]);self.assertTrue(r["verified"])
    def test_api(self):
        c=TestClient(app); self.assertEqual(c.post("/api/run",json={"case_id":"missing"}).status_code,404)
        self.assertIn("citation",c.post("/api/run",json={"case_id":"I1-1"}).json())
    def test_benchmark(self):
        b=benchmark()["results"];self.assertGreater(b[-1]["accuracy"],b[0]["accuracy"])

    def test_editable_incident(self):
        c=TestClient(app)
        self.assertEqual(len(c.get("/api/cases").json()["cases"]),45)
        r=c.post("/api/run",json={"case_id":"custom","query":"Unknown failure","logs":["ERROR status=429 retry-after: 25"],"method":"agent"}).json()
        self.assertEqual(r["cause"],"rate_limit");self.assertTrue(r["verified"]);self.assertEqual(len(r["retrieved"]),3)
        r=c.post("/api/run",json={"query":"Unknown failure","logs":["Unrecognized log"],"method":"agent"}).json();self.assertFalse(r["verified"])
    def test_conflict_abstention(self):
        c=TestClient(app)
        r=c.post("/api/run",json={"query":"Ambiguous alert","logs":["status=429 retry-after:","nxdomain dns_lookup_failed"],"method":"evidence"}).json()
        self.assertEqual(r["status"],"conflicting");self.assertIsNone(r["citation"]);self.assertEqual(r["cause"],"unknown")
        q=c.post("/api/run",json={"query":"Failure","logs":["status=429 retry-after:"],"method":"evidence"}).json()
        self.assertTrue(q["verified"]);self.assertEqual(q["candidates"][0]["signals"][0]["lines"],[1])
        b=c.get("/api/stress").json();self.assertEqual(len(b["trials"]),72);self.assertEqual(b["results"][-1]["unsafe_assertion_rate"],0)

    def test_lab_fixture(self):
        c=TestClient(app);r=c.post("/api/run",json={"case_id":"LAB-limit","method":"evidence"}).json()
        self.assertTrue(r["verified"]);self.assertEqual(r["cause"],"rate_limit")
