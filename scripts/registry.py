"""Build, submit once, or check the exact release. Run from the repo root with Python 3.11."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time
import tomllib
from urllib.error import URLError
from urllib.request import Request, urlopen
from zipfile import ZIP_DEFLATED, ZipFile

CONFIG = tomllib.loads(Path("pyproject.toml").read_text())
PROJECT = CONFIG["project"]
COMFY = CONFIG["tool"]["comfy"]
API = "https://api.comfy.org"
NAME = PROJECT["name"]
VERSION = PROJECT["version"]
ARCHIVE = Path("node.zip")
REQUIRED = {
    "__init__.py", "nodes.py", "gpt_image_nodes.py", "js/gpt_image.js",
    "config/kie_key.example.txt", "LICENSE", "README.md", "pyproject.toml",
}


def release_files():
    tracked = subprocess.check_output(["git", "ls-files", "-z"], text=True).split("\0")
    paths = set(REQUIRED)
    for name in filter(None, tracked):
        path = Path(name)
        if path.parent == Path("kie_api") and path.suffix == ".py":
            if path.name.startswith("test_") or path.name.endswith("_test.py"):
                raise ValueError(f"Move development tests to tests/: {name}")
            paths.add(name)
        if ((name.startswith("web/docs/") and path.suffix in {".md", ".svg"})
                or (name.startswith("prompts/") and path.suffix in {".md", ".txt"})
                or (name.startswith("example_workflows/") and path.suffix in {".json", ".md"})):
            paths.add(name)
    if not REQUIRED.issubset(tracked) or any(Path(p).is_symlink() for p in paths):
        raise ValueError("Missing tracked release file or unexpected symlink")
    return sorted(paths)


def verify(archive):
    paths = release_files()
    with ZipFile(archive) as package:
        if sorted(package.namelist()) != paths:
            raise ValueError("Archive contains unexpected, duplicate or missing files")
        for name in paths:
            if package.read(name) != Path(name).read_bytes():
                raise ValueError(f"Archive differs from checkout: {name}")
    print(f"Verified {NAME} {VERSION}, {len(paths)} files")


def pack():
    paths = release_files()
    subprocess.run(["ruff", "check", "--isolated", "--no-cache", "--select", "S102,S307,E702",
                    *[name for name in paths if name.endswith(".py")]], check=True)
    with ZipFile(ARCHIVE, "w", ZIP_DEFLATED) as package:
        for name in paths:
            package.write(name)
    verify(ARCHIVE)


def publish():
    # Same create-version and signed ZIP upload protocol as Comfy-Org/comfy-cli.
    verify(ARCHIVE)
    token = os.environ.get("REGISTRY_TOKEN")
    if not token:
        raise SystemExit("Missing registry token")
    body = {
        "personal_access_token": token,
        "node": {"id": NAME, "name": COMFY["DisplayName"], "icon": COMFY["Icon"],
                 "description": PROJECT["description"], "license": json.dumps(PROJECT["license"]),
                 "repository": PROJECT["urls"]["Repository"]},
        "node_version": {"version": VERSION, "dependencies": PROJECT.get("dependencies", [])},
    }
    url = f"{API}/publishers/{COMFY['PublisherId']}/nodes/{NAME}/versions"
    step = "create version"
    try:
        request = Request(url, data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
        with urlopen(request, timeout=45) as response:
            result = json.load(response)
            if response.status != 201 or result["node_version"]["version"] != VERSION:
                raise ValueError("Unexpected version response")
        step = "upload ZIP"
        signed = result["signedUrl"]
        if not signed.startswith("https://"):
            raise ValueError("Expected HTTPS upload URL")
        upload = Request(signed, data=ARCHIVE.read_bytes(), method="PUT",
                         headers={"Content-Type": "application/zip"})
        with urlopen(upload, timeout=90) as response:
            if response.status != 200:
                raise ValueError("Unexpected upload response")
    except Exception as error:
        # Never print the token, error body or signed upload URL.
        raise SystemExit(f"Could not {step} for {VERSION} ({type(error).__name__}, "
                         f"HTTP {getattr(error, 'code', 'unknown')}). Check registry before retrying.") from None
    print(f"Uploaded {NAME} {VERSION}. Registry review is separate.")


def findings_summary():
    """Only the versions list exposes status_reason. Keep raw reports out of CI logs."""
    url = f"{API}/nodes/{NAME}/versions?include_status_reason=true"
    try:
        with urlopen(Request(url, headers={"Cache-Control": "no-cache"}), timeout=15) as response:
            versions = json.load(response)
        record = next(v for v in versions if v["version"] == VERSION and v["node_id"] == NAME)
        report = json.loads(record["status_reason"])
    except (URLError, TimeoutError, ValueError, KeyError, TypeError, StopIteration):
        return f"Details unavailable. Check {url}"
    groups = {}
    if isinstance(report, list):
        for item in report:
            if not isinstance(item, dict):
                continue
            rule = str(item.get("issue_type", ""))
            if not re.fullmatch(r"[a-zA-Z0-9_-]+", rule):
                continue
            path = str(item.get("file_path", ""))
            safe_path = path if re.fullmatch(r"[a-zA-Z0-9_./-]+[.]py", path) else ""
            groups.setdefault(rule, []).append(safe_path)
    parts = []
    for rule, paths in groups.items():
        files = ", ".join(sorted(set(paths) - {""}))
        parts.append(f"{rule} ({len(paths)}) {files}".strip())
    return " | ".join([*parts, f"Full review for {VERSION} at {url}"])


def status():
    url = f"{API}/nodes/{NAME}/versions/{VERSION}"
    attempts = 1 if os.environ.get("GITHUB_EVENT_NAME") == "schedule" else 9
    for attempt in range(attempts):
        try:
            with urlopen(Request(url, headers={"Cache-Control": "no-cache"}), timeout=15) as response:
                record = json.load(response)
            if record["version"] != VERSION or record["node_id"] != NAME:
                raise ValueError("Wrong registry record")
            state = record["status"]
        except (URLError, TimeoutError, ValueError, KeyError):
            state = "Unavailable"
        print(f"{NAME} {VERSION} {state} — {url}", flush=True)
        if state == "NodeVersionStatusActive":
            return
        if state not in ("NodeVersionStatusPending", "Unavailable"):
            raise SystemExit(f"::error::Registry returned {state} for {VERSION}. {findings_summary()}")
        if attempt + 1 < attempts:
            time.sleep(15)
    if state == "Unavailable":
        raise SystemExit(f"::error::Could not verify {url}")
    print(f"::warning::Version {VERSION} is still pending. Daily checks will continue.")


if __name__ == "__main__":
    {"pack": pack, "publish": publish, "status": status}[sys.argv[1]]()
