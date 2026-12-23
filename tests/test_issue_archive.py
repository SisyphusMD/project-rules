import contextlib
import http.client
import importlib.util
import io
import os
import pathlib
import subprocess
import unittest
import urllib.error
from unittest import mock

import yaml

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / ".forgejo/scripts/issue-archive.py"
ENV = {"FORGEJO_URL": "https://forgejo.example", "REPO": "example/rules", "TOKEN": "job"}
with mock.patch.dict(os.environ, ENV):
    spec = importlib.util.spec_from_file_location("issue_archive", SCRIPT)
    issue_archive = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(issue_archive)


class IssueArchivePagesTest(unittest.TestCase):
    def test_unpaginated_comments_over_page_stops_after_one_fetch(self):
        all_61 = [{"id": i + 1, "body": f"c{i}"} for i in range(61)]
        calls = []

        def fake_get(path):
            calls.append(path)
            return all_61

        with mock.patch.object(issue_archive, "get", fake_get):
            got = list(issue_archive.pages("/issues/2/comments"))
        self.assertEqual(len(calls), 1)
        self.assertEqual([c["id"] for c in got], list(range(1, 62)))

    def test_unpaginated_exact_page_stops_on_repeat_without_duplicates(self):
        all_50 = [{"id": i + 1, "body": f"c{i}"} for i in range(50)]
        calls = []

        def fake_get(path):
            calls.append(path)
            return all_50

        with mock.patch.object(issue_archive, "get", fake_get):
            got = list(issue_archive.pages("/issues/2/comments"))
        self.assertEqual(len(calls), 2)
        self.assertEqual([c["id"] for c in got], list(range(1, 51)))

    def test_short_filtered_middle_page_keeps_walking_until_empty(self):
        pages_by_num = {
            1: [{"id": i} for i in range(1, 31)],
            2: [{"id": i} for i in range(31, 46)],
            3: [],
        }
        calls = []

        def fake_get(path):
            calls.append(path)
            return pages_by_num[int(path.rsplit("page=", 1)[1])]

        with mock.patch.object(issue_archive, "get", fake_get):
            got = list(issue_archive.pages("/issues?state=all&type=all"))
        self.assertEqual(len(calls), 3)
        self.assertEqual([c["id"] for c in got], list(range(1, 46)))

    def test_overlapping_pages_deduplicate_by_id_and_stop_when_none_new(self):
        pages_by_num = {
            1: [{"id": 1}, {"id": 2}],
            2: [{"id": 2}, {"id": 3}],
            3: [{"id": 3}],
        }
        with mock.patch.object(issue_archive, "get", lambda path: pages_by_num[int(path.rsplit("page=", 1)[1])]):
            got = list(issue_archive.pages("/issues/2/comments"))
        self.assertEqual([c["id"] for c in got], [1, 2, 3])


def http_error(code):
    return urllib.error.HTTPError("https://forgejo.example/x", code, "said no", {}, None)


class Cut(io.BytesIO):
    def read(self, *args):
        raise http.client.IncompleteRead(b"[")


class SlowBody(io.BytesIO):
    def read(self, *args):
        raise TimeoutError("timed out")


class IssueArchiveRetryTest(unittest.TestCase):
    TRANSIENT = (
        lambda: http_error(500),
        lambda: http_error(503),
        lambda: http_error(429),
        lambda: urllib.error.URLError(ConnectionRefusedError("refused")),
        lambda: TimeoutError("timed out"),
        lambda: ConnectionResetError("reset"),
        lambda: http.client.RemoteDisconnected("closed without response"),
        Cut,
        SlowBody,
    )

    def run_get(self, *answers):
        """get() against a server giving `answers` in turn: an exception is raised, a body read."""
        opened = mock.Mock(side_effect=answers)
        waits = []
        with mock.patch.object(issue_archive.urllib.request, "urlopen", opened), \
                mock.patch("time.sleep", waits.append), \
                mock.patch("random.random", return_value=0.0), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            try:
                result = issue_archive.get("/issues/2/comments")
            except Exception as e:
                result = e
        return result, opened.call_count, waits, err.getvalue()

    def test_a_transient_failure_is_retried(self):
        for make in self.TRANSIENT:
            failure = make()
            with self.subTest(failure=repr(failure)):
                got, calls, waits, _ = self.run_get(failure, io.BytesIO(b'[{"id": 1}]'))
                self.assertEqual((got, calls, waits), ([{"id": 1}], 2, [5]))

    def test_a_failure_that_lasts_is_raised_after_growing_waits(self):
        for make in self.TRANSIENT:
            answers = [make() for _ in range(4)]
            with self.subTest(failure=repr(answers[0])):
                got, calls, waits, err = self.run_get(*answers)
                self.assertIsInstance(got, (OSError, http.client.HTTPException))
                self.assertEqual((calls, waits), (4, [5, 15, 45]))
                self.assertIn("GET /issues/2/comments failed: ", err.splitlines()[-1])
                self.assertNotIn("retrying", err.splitlines()[-1])

    def test_a_4xx_other_than_429_fails_at_once(self):
        for code in (400, 401, 403, 404):
            with self.subTest(code=code):
                got, calls, waits, err = self.run_get(http_error(code))
                self.assertEqual((got.code, calls, waits), (code, 1, []))
                self.assertIn(f"HTTP Error {code}", err)

    def test_an_empty_body_is_none(self):
        self.assertEqual(self.run_get(io.BytesIO(b""))[:3], (None, 1, []))


class IssueArchiveSpreadTest(unittest.TestCase):
    ROOT = pathlib.Path(__file__).resolve().parents[1]

    def steps(self):
        workflow = yaml.safe_load((self.ROOT / ".forgejo/workflows/archive.yml").read_text())
        return workflow["jobs"]["archive"]["steps"]

    def step(self):
        return next(s for s in self.steps() if s["name"] == "Spread the start times")

    def delay(self, repo):
        script = 'sleep() { printf "slept %s\\n" "$1"; }\n' + self.step()["run"]
        out = subprocess.run(["bash", "-c", script], env={**os.environ, "REPO": repo},
                             capture_output=True, text=True, check=True).stdout
        return int(out.split("slept ")[1])

    def test_each_repo_waits_its_own_fixed_share_of_ten_minutes(self):
        repos = [f"example/repo-{i}" for i in range(12)]
        delays = [self.delay(repo) for repo in repos]
        self.assertEqual(delays, [self.delay(repo) for repo in repos])
        self.assertTrue(all(0 <= d < 600 for d in delays), delays)
        self.assertGreater(len(set(delays)), 10, delays)

    def test_the_wait_comes_right_before_the_export(self):
        names = [s["name"] for s in self.steps()]
        self.assertEqual(names[names.index("Spread the start times") + 1],
                         "Export to the issue-archive branch")


if __name__ == "__main__":
    unittest.main()
