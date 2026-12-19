"""Offline release checks. No credentials, registry calls or ComfyUI imports."""
from io import BytesIO
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from unittest.mock import patch
from zipfile import ZipFile

from scripts import registry


class RegistryResponse(BytesIO):
    status: int


def response(data, code=200):
    result = RegistryResponse(json.dumps(data).encode())
    result.status = code
    return result


def record(status):
    return response({"version": registry.VERSION, "node_id": registry.NAME,
                     "status": "NodeVersionStatus" + status})


class RegistryTests(unittest.TestCase):
    def test_release_layout(self):
        files = registry.release_files()
        for path in ("kie_api/nanobanana3.py", "js/gpt_image.js", "LICENSE", "README.md",
                     "web/docs/KIE_NanoBanana3_Image.md", "config/kie_key.example.txt"):
            self.assertIn(path, files)
        self.assertFalse(any(p.startswith(("tests/", "scripts/", ".", "_internal/"))
                             or "RESEARCH" in p or p == "config/kie_key.txt" for p in files))

    def test_unexpected_file_blocks_upload(self):
        with TemporaryDirectory() as folder, patch.object(registry, "urlopen") as send, \
                patch.object(registry, "ARCHIVE", Path(folder) / "node.zip"):
            with ZipFile(registry.ARCHIVE, "w") as package:
                for path in registry.release_files():
                    package.write(path)
                package.writestr("tests/extra.py", b"")
            with self.assertRaises(ValueError):
                registry.publish()
            send.assert_not_called()

    @patch.dict(os.environ, REGISTRY_TOKEN="dummy")
    @patch.object(registry, "urlopen")
    def test_upload_exact_verified_bytes(self, send):
        with TemporaryDirectory() as folder, patch.object(registry, "ARCHIVE", Path(folder) / "node.zip"):
            with ZipFile(registry.ARCHIVE, "w") as package:
                for path in registry.release_files():
                    package.write(path)
            send.side_effect = [response({"node_version": {"version": registry.VERSION},
                                          "signedUrl": "https://example.org/upload"}, 201),
                                response({})]
            registry.publish()
            create, upload = (call.args[0] for call in send.call_args_list)
            self.assertEqual(json.loads(create.data)["node_version"]["version"], registry.VERSION)
            self.assertEqual(upload.get_method(), "PUT")
            self.assertEqual(upload.data, registry.ARCHIVE.read_bytes())
            self.assertFalse(upload.has_header("Authorization"))

    @patch.dict(os.environ, GITHUB_EVENT_NAME="push")
    @patch.object(registry.time, "sleep")
    @patch.object(registry, "urlopen")
    def test_pending_then_active(self, fetch, sleep):
        fetch.side_effect = [record("Pending"), record("Active")]
        registry.status()
        sleep.assert_called_once()
        self.assertEqual(fetch.call_args.args[0].get_method(), "GET")

    @patch.object(registry, "urlopen")
    def test_reason_summary_selects_exact_version_without_dumping_report(self, fetch):
        issue = {"issue_type": "python_sensitive_file_access", "file_path": "kie_api/video.py",
                 "line_number": 35, "code_snippet": "private content"}
        fetch.return_value = response([
            {"version": "older", "status_reason": "unrelated"},
            {"version": registry.VERSION, "node_id": registry.NAME,
             "status_reason": json.dumps([issue, issue, {"issue_type": "python_network_operations"}])},
        ])
        summary = registry.findings_summary()
        self.assertIn("python_sensitive_file_access (2)", summary)
        self.assertIn("kie_api/video.py", summary)
        self.assertIn("python_network_operations (1)", summary)
        self.assertNotIn("private content", summary)
        self.assertIn("include_status_reason=true", fetch.call_args.args[0].full_url)

    @patch.dict(os.environ, GITHUB_EVENT_NAME="schedule")
    @patch.object(registry, "urlopen")
    def test_daily_check_rejects_flagged_and_unavailable(self, fetch):
        for state in ("Flagged", "Banned", "Deleted"):
            fetch.side_effect = [record(state), TimeoutError()]
            with self.assertRaisesRegex(SystemExit, state):
                registry.status()
        fetch.side_effect = TimeoutError()
        with self.assertRaisesRegex(SystemExit, "Could not verify"):
            registry.status()
