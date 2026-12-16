"""Use the actual FastAPI router and substitute only the identity provider."""
import tempfile
import unittest
from pathlib import Path

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.authruntime.deps import RequestContext, get_current_user
from app.fit_routes import create_v1_fit_router
from app.fit_store import create_fit
from test_fit_convergence import seed


class GuardHTTPTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        root = Path(tmp.name)
        create_fit(root, "ws-a", seed(root, ["a"]))
        app = FastAPI()
        app.dependency_overrides[get_current_user] = lambda: RequestContext("user", "", False, "standard_user", "ws-a")
        app.include_router(create_v1_fit_router(root))
        self.client = TestClient(app)
        self.url = "/api/v1/workspaces/ws-a/fit-assessments"

    def test_preflight(self):
        self.assertEqual(self.client.get(self.url + "/fa1/preflight").status_code, 200)
        self.assertEqual(self.client.get(self.url.replace("ws-a", "other") + "/fa1/preflight").status_code, 404)

    def test_client_cannot_decide(self):
        payload = {"fit_assessment_id": "other", "status": "decided", "workspace_id": "ws-a",
                   "verdict": {"verdict": "PURSUE"}}
        self.assertEqual(self.client.post(self.url, json=payload).status_code, 403)
        self.assertEqual(self.client.patch(self.url + "/fa1", json=dict(payload, expected_version=1)).status_code, 403)
