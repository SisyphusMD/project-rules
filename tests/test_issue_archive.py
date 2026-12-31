import contextlib
import http.client
import importlib.util
import io
import json
import os
import pathlib
import subprocess
import tempfile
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

        def fake_get(path, check):
            calls.append(path)
            return all_61

        with mock.patch.object(issue_archive, "get", fake_get):
            got = list(issue_archive.pages("/issues/2/comments", mock.Mock()))
        self.assertEqual(len(calls), 1)
        self.assertEqual([c["id"] for c in got], list(range(1, 62)))

    def test_unpaginated_exact_page_stops_on_repeat_without_duplicates(self):
        all_50 = [{"id": i + 1, "body": f"c{i}"} for i in range(50)]
        calls = []

        def fake_get(path, check):
            calls.append(path)
            return all_50

        with mock.patch.object(issue_archive, "get", fake_get):
            got = list(issue_archive.pages("/issues/2/comments", mock.Mock()))
        self.assertEqual(len(calls), 2)
        self.assertEqual([c["id"] for c in got], list(range(1, 51)))

    def test_short_filtered_middle_page_keeps_walking_until_empty(self):
        pages_by_num = {
            1: [{"id": i} for i in range(1, 31)],
            2: [{"id": i} for i in range(31, 46)],
            3: [],
        }
        calls = []

        def fake_get(path, check):
            calls.append(path)
            return pages_by_num[int(path.rsplit("page=", 1)[1])]

        with mock.patch.object(issue_archive, "get", fake_get):
            got = list(issue_archive.pages("/issues?state=all&type=all", mock.Mock()))
        self.assertEqual(len(calls), 3)
        self.assertEqual([c["id"] for c in got], list(range(1, 46)))

    def test_overlapping_pages_deduplicate_by_id_and_stop_when_none_new(self):
        pages_by_num = {
            1: [{"id": 1}, {"id": 2}],
            2: [{"id": 2}, {"id": 3}],
            3: [{"id": 3}],
        }
        with mock.patch.object(issue_archive, "get", lambda path, check: pages_by_num[int(path.rsplit("page=", 1)[1])]):
            got = list(issue_archive.pages("/issues/2/comments", mock.Mock()))
        self.assertEqual([c["id"] for c in got], [1, 2, 3])


def http_error(code):
    return urllib.error.HTTPError("https://forgejo.example/x", code, "said no", {}, None)


class Cut(io.BytesIO):
    def read(self, *args):
        raise http.client.IncompleteRead(b"[")


class SlowBody(io.BytesIO):
    def read(self, *args):
        raise TimeoutError("timed out")


IDS = issue_archive.every(lambda item: issue_archive.require(item, id=int))


def body(text, total=None):
    """A 200 answer; Forgejo sends the length of a whole list as X-Total-Count."""
    answer = io.BytesIO(text if isinstance(text, bytes) else json.dumps(text).encode())
    answer.headers = {} if total is None else {"X-Total-Count": str(total)}
    return answer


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
        lambda: body(b""),
        lambda: body(b"null"),
        lambda: body(b'[{"id": 1}'),
        lambda: body(b'[{"id": 1}, null]'),
        lambda: body(b'[{"id": 1}, {"id": null}]'),
    )

    def run_get(self, *answers, check=IDS):
        """get() against a server giving `answers` in turn: an exception is raised, a body read."""
        opened = mock.Mock(side_effect=answers)
        waits = []
        with mock.patch.object(issue_archive.urllib.request, "urlopen", opened), \
                mock.patch("time.sleep", waits.append), \
                mock.patch("random.random", return_value=0.0), \
                contextlib.redirect_stderr(io.StringIO()) as err:
            try:
                result = issue_archive.get("/issues/2/comments", check)
            except Exception as e:
                result = e
        return result, opened.call_count, waits, err.getvalue()

    def test_a_transient_failure_is_retried(self):
        for make in self.TRANSIENT:
            failure = make()
            with self.subTest(failure=repr(failure)):
                got, calls, waits, _ = self.run_get(failure, body(b'[{"id": 1}]'))
                self.assertEqual((got, calls, waits), ([{"id": 1}], 2, [5]))

    def test_a_failure_that_lasts_is_raised_after_growing_waits(self):
        for make in self.TRANSIENT:
            answers = [make() for _ in range(4)]
            with self.subTest(failure=repr(answers[0])):
                got, calls, waits, err = self.run_get(*answers)
                self.assertIsInstance(got, (OSError, http.client.HTTPException, ValueError, issue_archive.Partial))
                self.assertEqual((calls, waits), (4, [5, 15, 45]))
                self.assertIn("GET /issues/2/comments failed: ", err.splitlines()[-1])
                self.assertNotIn("retrying", err.splitlines()[-1])

    def test_a_4xx_other_than_429_fails_at_once(self):
        for code in (400, 401, 403, 404):
            with self.subTest(code=code):
                got, calls, waits, err = self.run_get(http_error(code))
                self.assertEqual((got.code, calls, waits), (code, 1, []))
                self.assertIn(f"HTTP Error {code}", err)

    def test_an_empty_list_is_whole(self):
        self.assertEqual(self.run_get(body(b"[]"))[:3], ([], 1, []))

    def test_a_pull_without_its_branches_is_retried(self):
        whole = {"head": {"ref": "fix"}, "base": {"ref": "main"}, "merged": False}
        for broken in ({**whole, "head": None}, {**whole, "base": {"ref": None}}, {**whole, "merged": None}):
            with self.subTest(broken=broken):
                got = self.run_get(body(broken), body(whole),
                                   check=lambda data, _: issue_archive.whole_pull(data))
                self.assertEqual(got[:3], (whole, 2, [5]))


WHO = {"user": {"login": "cody"}, "created_at": "2026-12-01T00:00:00Z"}
URL = "https://forgejo.example/example/rules"
ANSWERS = {
    "/labels": [{"id": 3, "name": "bug", "color": "f00"}],
    "/milestones?state=all": [{"id": 1, "title": "One", "state": "open"}],
    "/issues?state=all&type=all": [
        {**WHO, "id": 11, "number": 1, "title": "First", "state": "open", "labels": [{"name": "bug"}], "body": "",
         "html_url": f"{URL}/issues/1", "pull_request": None, "assignees": [{"login": "anna"}]},
        {**WHO, "id": 12, "number": 2, "title": "Second", "state": "closed", "labels": [], "body": "text",
         "html_url": f"{URL}/pulls/2", "pull_request": {"merged": True}, "assignees": None}],
    "/issues/1/comments": [{**WHO, "id": 5, "body": "a comment"}],
    "/issues/2/comments": [],
    "/pulls/2": {"head": {"ref": "fix"}, "base": {"ref": "main"}, "merged": True},
    "/pulls/2/reviews": [{"id": 7, "user": None, "team": {"name": "owners"}, "state": "REQUEST_REVIEW"},
                         {"id": 9, "user": {"login": "anna"}, "team": None, "state": "APPROVED"}],
    "/pulls/2/reviews/7/comments": [],
    "/pulls/2/reviews/9/comments": [{**WHO, "id": 8, "body": "a remark", "path": "x.py"}],
}
# For each answer, the parts whose loss would leave a hole in the archive.
PARTS = {
    "/labels": ("name", "color"),
    "/milestones?state=all": ("id", "title", "state"),
    "/issues?state=all&type=all": ("number", "title", "state", "user", "user.login", "labels", "body", "created_at",
                                   "html_url"),
    "/issues/1/comments": ("id", "user", "user.login", "body", "created_at"),
    "/pulls/2": ("head", "head.ref", "base", "base.ref", "merged"),
    "/pulls/2/reviews": ("id", "state"),
    "/pulls/2/reviews/9/comments": ("id", "user", "user.login", "body", "created_at"),
}


def without(whole, part):
    outer, _, inner = part.partition(".")
    return {**whole, outer: {**whole[outer], inner: None} if inner else None}


class IssueArchiveExportTest(unittest.TestCase):
    """The whole export against a server that breaks one part of one answer."""

    def export(self, broken=None, answer=None):
        """Export with `broken` answering `answer` every time; returns the files, or what stopped it."""
        def urlopen(request, timeout):
            path, _, page = request.full_url.removeprefix(issue_archive.BASE).partition("page=")
            path = path.removesuffix("limit=50&").rstrip("?&")
            if path == broken:
                return body(answer)
            whole = ANSWERS[path]
            total = len(whole) if isinstance(whole, list) else None
            return body(whole if page in ("", "1") else [], total)

        with tempfile.TemporaryDirectory() as out, \
                mock.patch.dict(os.environ, ENV), \
                mock.patch.object(issue_archive.urllib.request, "urlopen", urlopen), \
                mock.patch("time.sleep"), contextlib.redirect_stderr(io.StringIO()), \
                contextlib.redirect_stdout(io.StringIO()):
            try:
                issue_archive.main(out)
            except issue_archive.Partial as e:
                return e
            return {p.name: p.read_text() for p in pathlib.Path(out).rglob("*") if p.is_file()}

    def test_a_whole_tracker_is_exported(self):
        files = self.export()
        self.assertEqual(sorted(files), ["0001-first.md", "0002-second.md", "README.md", "items.json", "labels.json",
                                         "milestones.json"])
        self.assertIn("a comment", files["0001-first.md"])
        self.assertIn("- fix -> main, merged: True", files["0002-second.md"])
        self.assertIn("a remark", files["0002-second.md"])

    def refused(self, path, answer):
        with self.subTest(path=path, answer=answer):
            self.assertIsInstance(self.export(path, answer), issue_archive.Partial)

    def test_no_partial_answer_ends_up_in_the_archive(self):
        for path, parts in PARTS.items():
            for part in parts:
                whole = ANSWERS[path]
                self.refused(path, [without(whole[0], part), *whole[1:]] if isinstance(whole, list)
                             else without(whole, part))

    def test_null_is_not_an_empty_list(self):
        for path, whole in ANSWERS.items():
            if isinstance(whole, list):
                self.refused(path, None)
                self.refused(path, [*whole, None])

    def test_an_empty_answer_that_contradicts_the_count_is_partial(self):
        with mock.patch.object(issue_archive, "BASE", "x"):
            for seen, total, partial in ((0, 1, True), (0, 0, False), (2, 3, True), (2, 2, False)):
                answers = [body([{"id": n} for n in range(seen)], total)] if seen else []
                answers += [body([], total) for _ in range(4)]
                with self.subTest(seen=seen, total=total), mock.patch("time.sleep"), \
                        contextlib.redirect_stderr(io.StringIO()), mock.patch.object(issue_archive.urllib.request, "Request"), \
                        mock.patch.object(issue_archive.urllib.request, "urlopen", side_effect=answers):
                    walk = issue_archive.pages("/labels", mock.Mock())
                    if partial:
                        self.assertRaisesRegex(issue_archive.Partial, f"after {seen} of {total}", list, walk)
                    else:
                        self.assertEqual(len(list(walk)), seen)

    def test_a_pull_that_reads_as_an_issue_is_partial(self):
        path = "/issues?state=all&type=all"
        first, second = ANSWERS[path]
        self.refused(path, [first, {**second, "pull_request": None}])

    def test_nameless_labels_assignees_and_reviewers_are_partial(self):
        path = "/issues?state=all&type=all"
        first, second = ANSWERS[path]
        for change in ({"labels": [None]}, {"labels": [{"name": None}]}, {"assignees": [None]}, {"assignees": [{}]}):
            self.refused(path, [{**first, **change}, second])
        for user in (None, {}, {"login": None}):
            self.refused("/pulls/2/reviews", [{"id": 9, "user": user, "team": None, "state": "APPROVED"}])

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
