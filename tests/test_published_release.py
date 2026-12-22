import contextlib
import email.message
import hashlib
import importlib.util
import io
import json
import pathlib
import unittest
import urllib.error
from unittest import mock

HELPER = pathlib.Path(__file__).parents[1] / "shared/packaging/published-release.py"
spec = importlib.util.spec_from_file_location("published_release", HELPER)
pr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pr)


class Fake:
    def __init__(self, tags, listed=None):
        self.tags, self.listed = tags, set(tags) if listed is None else listed

    def inventory(self):
        return self.listed

    def digest(self, tag):
        return self.tags.get(tag)


class PlanTest(unittest.TestCase):
    def test_first_publication(self):
        self.assertEqual(pr.plan(Fake({}), "0.1.0"), ("", []))
        self.assertEqual(pr.plan(Fake({"0.1.0": "a", "0.1": "a"}), "0.1.1"), ("", []))

    def test_rerun_of_the_newest_release_changes_nothing(self):
        tags = {"0.1.9": "a", "0.1.10": "b", "0.1": "b", "0": "b"}
        self.assertEqual(pr.plan(Fake(tags), "0.1.10"), ("b", []))

    def test_rerun_repairs_aliases_a_failed_run_left(self):
        self.assertEqual(pr.plan(Fake({"0.1.9": "a", "0.1.10": "b", "0.1": "a"}), "0.1.10"),
                         ("b", ["0.1", "0"]))

    def test_aliases_of_a_newer_release_are_left_alone(self):
        tags = {"0.1.9": "a", "0.2.0": "b", "0.1": "x", "0": "b"}
        self.assertEqual(pr.plan(Fake(tags), "0.1.9"), ("a", ["0.1"]))

    def test_retired_version_is_refused(self):
        with self.assertRaisesRegex(RuntimeError, "newer release"):
            pr.plan(Fake({"0.2.0": "b"}), "0.1.9")

    def test_rolling_tags_that_outlive_their_release_stop_a_build(self):
        for tags, version in (({"1.3": "a", "1": "a"}, "1.3.0"),   # its own numbered tag is gone
                              ({"1.3": "a", "1": "a"}, "1.2.3"),   # a newer minor existed
                              ({"2": "a"}, "1.2.3"),               # a newer major existed
                              ({"1.2.0": "x", "1": "a"}, "1.2.1"),
                              ({"1.2.0": "a", "1.2": "a", "1": "a"}, "1.3.0-")):
            with self.subTest(tags=tags, version=version), self.assertRaises((RuntimeError, ValueError)):
                pr.plan(Fake(tags), version)

    def test_a_new_minor_or_major_may_follow_older_rolling_tags(self):
        tags = {"1.2.0": "a", "1.2": "a", "1": "a", "latest": "a", "sha256:" + "0" * 64: "a"}
        for version in ("1.2.1", "1.3.0", "2.0.0"):
            self.assertEqual(pr.plan(Fake(tags), version), ("", []))

    def test_a_rolling_tag_a_failed_run_left_on_an_older_release_is_no_obstacle(self):
        tags = {"1.2.0": "a", "1.2.1": "b", "1.2": "a", "1": "a"}
        self.assertEqual(pr.plan(Fake(tags), "1.2.2"), ("", []))

    def test_inventory_and_registry_must_agree(self):
        for fake in (Fake({"0.1.0": "a"}, listed=set()), Fake({}, listed={"0.1.0"})):
            with self.assertRaisesRegex(RuntimeError, "disagree"):
                pr.plan(fake, "0.1.0")

    def test_only_numbered_versions(self):
        for version in ("v0.1.0", "0.1", "01.1.0", "0.1.0-rc.1", "latest", "", "0.1.0\n"):
            with self.assertRaises(ValueError):
                pr.plan(Fake({}), version)


def reply(body, status=200, digest=None):
    headers = email.message.Message()
    if digest:
        headers["Docker-Content-Digest"] = digest
    response = mock.MagicMock(status=status, headers=headers)
    response.read.return_value = body
    return contextlib.nullcontext(response)


def row(version, name="app", kind="container"):
    return {"name": name, "type": kind, "version": version}


class RegistryTest(unittest.TestCase):
    def setUp(self):
        self.registry = pr.Registry("git.example.com", "owner/app", "secret-token")
        patcher = mock.patch.object(pr.time, "sleep")
        patcher.start()
        self.addCleanup(patcher.stop)

    def answers(self, *replies):
        return mock.patch.object(pr.OPENER, "open", side_effect=replies)

    def error(self, code, body=b""):
        return urllib.error.HTTPError("https://x", code, "no", email.message.Message(),
                                      io.BytesIO(body))

    def test_inventory_reads_to_the_empty_page_and_ignores_other_packages(self):
        pages = [json.dumps([row("0.1.0"), row("9.9.9", name="app-extra"), row("8.0.0", kind="npm")]),
                 json.dumps([row("0.1.1")]), "[]"]
        with self.answers(*(reply(page.encode()) for page in pages)):
            self.assertEqual(self.registry.inventory(), {"0.1.0", "0.1.1"})

    def test_a_repeated_page_is_not_a_complete_inventory(self):
        page = json.dumps([row("0.1.0")]).encode()
        with self.answers(reply(page), reply(page)), self.assertRaisesRegex(RuntimeError, "repeats"):
            self.registry.inventory()

    def test_an_endless_inventory_is_refused(self):
        page = json.dumps([row("1.0.0", name="other")]).encode()
        with self.answers(*(reply(page) for _ in range(pr.MAX_PAGES))), \
                self.assertRaisesRegex(RuntimeError, "did not end"):
            self.registry.inventory()

    def test_unreadable_inventory_never_reads_as_empty(self):
        for answer in (self.error(401), self.error(403), self.error(404), reply(b'{"message":"x"}')):
            with self.answers(answer), self.assertRaises(RuntimeError) as caught:
                self.registry.inventory()
            self.assertNotIn("secret-token", str(caught.exception))

    def test_a_cut_off_inventory_never_reads_as_a_first_publication(self):
        out = io.StringIO()
        with mock.patch.dict(pr.os.environ, ENV, clear=True), self.answers(reply(b'[{"name": "app"')), \
                contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as caught:
            pr.main(["x", "0.1.0"])
        self.assertEqual(out.getvalue(), "")
        self.assertTrue(str(caught.exception).startswith("published-release: "))

    def test_server_errors_are_retried_then_raised(self):
        with self.answers(self.error(502), OSError(), reply(b"[]")):
            self.assertEqual(self.registry.inventory(), set())
        with self.answers(self.error(502), self.error(502), self.error(502)), \
                self.assertRaisesRegex(RuntimeError, "HTTP 502"):
            self.registry.inventory()

    def test_digest(self):
        token, body = reply(b'{"token":"t"}'), b'{"schemaVersion":2}'
        own = "sha256:" + hashlib.sha256(body).hexdigest()
        with self.answers(token, reply(body, digest=own),
                          self.error(404, b'{"errors":[{"code":"MANIFEST_UNKNOWN"}]}'),
                          reply(body, digest="sha256:" + "0" * 64)):
            self.assertEqual(self.registry.digest("0.1.0"), own)
            self.assertIsNone(self.registry.digest("0.1.1"))
            with self.assertRaisesRegex(RuntimeError, "does not match"):
                self.registry.digest("0.1.2")

    def test_a_vague_404_is_not_proof_of_absence(self):
        self.registry.bearer = "t"
        for body in (b"", b"Not found.\n", b'{"errors":[]}', b'{"errors":[{"code":"DENIED"}]}', b"[]"):
            with self.subTest(body=body), self.answers(self.error(404, body)), \
                    self.assertRaisesRegex(RuntimeError, "without the registry"):
                self.registry.digest("0.1.0")

    def test_an_unusable_registry_token_is_refused(self):
        for body in (b'{"token":""}', b'{"token":null}', b'{"token":"a\\nb"}'):
            with self.subTest(body=body), self.answers(reply(body)), \
                    self.assertRaisesRegex(RuntimeError, "unusable token"):
                self.registry.digest("0.1.0")

    def test_redirects_are_not_followed(self):
        handlers = [h for h in pr.OPENER.handlers
                    if isinstance(h, pr.urllib.request.HTTPRedirectHandler)]
        self.assertEqual([type(h) for h in handlers], [pr.NoRedirect])
        self.assertIsNone(handlers[0].redirect_request(None, None, 302, "", {}, "https://evil"))
        with self.answers(self.error(302)), self.assertRaisesRegex(RuntimeError, "HTTP 302"):
            self.registry.inventory()

    def test_bad_settings_are_refused(self):
        for host, image, token in (("https://x", "o/a", "t"), ("x", "a", "t"), ("x", "o/a", ""),
                                   ("x", "o/a", "secret-token\n")):
            with self.assertRaises(ValueError) as caught:
                pr.Registry(host, image, token)
            self.assertNotIn("secret-token", str(caught.exception))


ENV = {"REGISTRY_HOST": "git.example.com", "REPOSITORY": "owner/app", "PACKAGE_TOKEN": "t"}


class MainTest(unittest.TestCase):
    def run_main(self, result):
        out = io.StringIO()
        with mock.patch.dict(pr.os.environ, ENV, clear=True), \
                mock.patch.object(pr, "plan", side_effect=[result]), contextlib.redirect_stdout(out):
            pr.main(["x", "0.1.0"])
        return out.getvalue()

    def test_output(self):
        self.assertEqual(self.run_main(("sha256:a", ["0.1", "0"])), "digest=sha256:a\naliases=0.1 0\n")

    def test_failure_prints_no_digest_line(self):
        out = io.StringIO()
        with mock.patch.dict(pr.os.environ, ENV, clear=True), \
                mock.patch.object(pr, "plan", side_effect=RuntimeError("no")), \
                contextlib.redirect_stdout(out), self.assertRaises(SystemExit) as caught:
            pr.main(["x", "0.1.0"])
        self.assertEqual((out.getvalue(), str(caught.exception)), ("", "published-release: no"))


if __name__ == "__main__":
    unittest.main()
