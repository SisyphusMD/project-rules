import importlib.util
import os
import pathlib
import unittest
from unittest import mock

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


if __name__ == "__main__":
    unittest.main()
