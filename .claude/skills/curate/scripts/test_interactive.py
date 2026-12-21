"""Browser tests for the pages in interactive/.

Run with: python3 .claude/skills/curate/scripts/test_interactive.py

Serves the repository over HTTP on a free local port and opens interactive_tests.html in headless
Chrome, which loads each page in a frame, drives it and posts the results back to the server. Needs
Google Chrome or Chromium; set CHROME to its path if it is not found. Skipped when there is none.
"""
import functools
import json
import os
import shutil
import subprocess
import tempfile
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
HARNESS = Path(__file__).with_name("interactive_tests.html").relative_to(ROOT).as_posix()
MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def find_chrome():
    for candidate in (os.environ.get("CHROME"), MAC_CHROME, *map(shutil.which, ("google-chrome", "chromium", "chromium-browser", "chrome"))):
        if candidate and Path(candidate).is_file():
            return candidate
    return None


class Handler(SimpleHTTPRequestHandler):
    """Serves the repository, and takes the harness's results as a POST to /results."""

    def log_message(self, *args):
        pass

    def do_POST(self):
        if self.path != "/results":
            self.send_error(404)
            return
        self.server.results = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        self.send_response(204)
        self.end_headers()
        self.server.done.set()


def run_harness(chrome, timeout=120):
    """Return (results, browser log) from one run of the harness page; results is None on a timeout."""
    server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Handler, directory=str(ROOT)))
    server.results, server.done = None, threading.Event()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        with tempfile.TemporaryDirectory() as profile, tempfile.TemporaryFile("w+") as log:
            url = f"http://127.0.0.1:{server.server_port}/{HARNESS}"
            browser = subprocess.Popen(
                [chrome, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                 f"--user-data-dir={profile}", "--autoplay-policy=no-user-gesture-required",
                 "--enable-logging=stderr", "--v=0", url],
                stdout=subprocess.DEVNULL, stderr=log, text=True)
            try:
                server.done.wait(timeout)
            finally:
                browser.terminate()
                try:
                    browser.wait(10)
                except subprocess.TimeoutExpired:
                    browser.kill()
                    browser.wait()
            log.seek(0)
            return server.results, log.read()
    finally:
        server.shutdown()
        server.server_close()


@unittest.skipUnless(find_chrome(), "no Chrome or Chromium found; set CHROME to its path")
class InteractivePages(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.results, cls.log = run_harness(find_chrome())

    def test_harness_finished(self):
        self.assertIsNotNone(self.results, "the test page did not finish; browser log:\n" + self.log[-3000:])

    def test_pages(self):
        for result in self.results or []:
            with self.subTest(result["name"]):
                self.assertTrue(result["ok"], result["detail"])

    def test_no_script_errors(self):
        errors = [line for line in self.log.splitlines() if "Uncaught" in line]
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
