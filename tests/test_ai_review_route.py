"""The AI review's strong route (#169): risk labels, the primary's first-token wait, the gateway."""
import contextlib
import importlib.util
import io
import json
import os
import pathlib
import signal
import time
import unittest
import urllib.error
from http.client import IncompleteRead
from unittest import mock

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCRIPT = ROOT / ".forgejo/scripts/ai-review.py"
ENV = {"FORGEJO_URL": "https://forgejo.example", "REPO": "example/rules", "TOKEN": "job", "AI_REVIEW": "required"}
with mock.patch.dict(os.environ, {**ENV, "FIRST_TOKEN_SECONDS": "300"}):
    spec = importlib.util.spec_from_file_location("ai_review_route", SCRIPT)
    ai_review = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ai_review)

# Pinned, so a shell that exports the strong pair or a wait does not change what the tests see.
PRIMARY = {"MODEL": "qwen", "LLM_URL": "http://studio/v1/chat/completions", "LLM_URL_STRONG": "", "MODEL_STRONG": ""}
STRONG = {**PRIMARY, "LLM_URL_STRONG": "http://gateway/v1/chat/completions", "MODEL_STRONG": "codex/sol"}
VERDICT = {"summary": "ok", "findings": []}


class Response:
    """A urlopen result: a context manager that is either iterated (a stream) or read (a reply)."""

    def __init__(self, lines=(), body=None, stall=0):
        self.lines, self.body, self.stall = lines, body, stall

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False

    def read(self):
        return json.dumps(self.body).encode()

    def __iter__(self):
        if self.stall:
            time.sleep(self.stall)
        for line in self.lines:
            if isinstance(line, Exception):
                raise line
            yield line.encode() if isinstance(line, str) else (b"data: " + json.dumps(line).encode() + b"\n")


def delta(content="", reasoning="", finish=None, usage=None):
    chunk = {"choices": [{"delta": {"content": content, "reasoning_content": reasoning}, "finish_reason": finish}]}
    return {**chunk, "usage": usage} if usage else chunk


def answer_stream():
    return [": keepalive\n", {"choices": [{"delta": {"role": "assistant"}}]}, delta(reasoning="thinking"),
            delta(content=json.dumps(VERDICT)), delta(finish="stop"),
            {"choices": [], "usage": {"completion_tokens": 9}}, "data: [DONE]\n"]


def http(code, retry=None):
    headers = {"Retry-After": retry} if retry is not None else {}
    return urllib.error.HTTPError("http://x", code, "err", headers, None)


class Route(unittest.TestCase):
    def setUp(self):
        ai_review.ROUTE.clear()
        ai_review.ROUTE.update(strong=False, why="")
        ai_review.FIRST_TOKEN.update(by=None, wait=None)
        self.sent, self.sleeps = [], []
        self.addCleanup(signal.alarm, 0)

    def ask(self, responses, env=STRONG, schema=None):
        """ask_model against urlopen results in order; returns (result or exception, stdout)."""
        responses = iter(responses)

        def urlopen(req, timeout):
            self.sent.append((req.full_url, json.loads(req.data)))
            item = next(responses)
            if isinstance(item, Exception):
                raise item
            return item

        out = io.StringIO()
        with mock.patch.dict(os.environ, env), mock.patch.object(ai_review.urllib.request, "urlopen", urlopen), \
                mock.patch.object(ai_review.time, "sleep", self.sleeps.append), contextlib.redirect_stdout(out):
            try:
                return ai_review.ask_model([{"role": "user", "content": "review"}], schema), out.getvalue()
            except Exception as e:
                return e, out.getvalue()
            finally:
                self.route = ai_review.route_name()

    def test_without_a_strong_route_the_primary_is_asked_once_as_on_main(self):
        result, _ = self.ask([Response(answer_stream())], env=PRIMARY)
        self.assertEqual(result, VERDICT)
        self.assertEqual(len(self.sent), 1)
        self.assertTrue(self.sent[0][1]["stream"])
        self.assertNotIn("stream_options", self.sent[0][1])
        self.assertIsNone(self.route)
        # A silent primary is #166's stall there, never a move to a route the owner has not set.
        self.setUp()
        result, _ = self.ask([urllib.error.URLError(TimeoutError("timed out"))], env=PRIMARY)
        self.assertIsInstance(result, ai_review.ModelStalled)
        self.assertFalse(ai_review.ROUTE["strong"])

    def test_a_streamed_primary_answer_is_read_whole(self):
        result, out = self.ask([Response(answer_stream())])
        self.assertEqual(result, VERDICT)
        url, body = self.sent[0]
        self.assertEqual((url, body["model"], body["stream"]), (PRIMARY["LLM_URL"], "qwen", True))
        # The same body as without a strong route: only the first-token alarm differs.
        self.assertNotIn("stream_options", body)
        self.assertIn('"completion_tokens": 9', out)
        self.assertIn("finish_reason=stop", out)
        self.assertEqual(self.route, "primary route, qwen")

    def test_a_streamed_answer_cut_off_mid_reasoning_is_restated_as_before(self):
        stream = [delta(reasoning="long"), delta(finish="length")]
        result, _ = self.ask([Response(stream)])
        self.assertIsInstance(result, ai_review.ReasoningCutOff)
        self.assertEqual(result.raw, {"reasoning": "long"})

    def test_a_primary_that_fails_before_any_token_hands_the_review_to_the_strong_route(self):
        for failure in (http(503), urllib.error.URLError(TimeoutError("timed out")),
                        Response([{"error": {"message": "queue full"}}]), Response([": keepalive\n"]),
                        Response(["data: {not json\n"]), Response([IncompleteRead(b"")]),
                        Response([{"choices": [None]}]), Response([{"choices": 7}]),
                        Response([{"choices": [{"delta": {"role": "assistant"}}]}, delta(finish="stop"),
                                  "data: [DONE]\n"]),
                        Response(['{"choices": [{"message": {"content": ""}}]}\n'])):
            with self.subTest(failure=failure):
                self.setUp()
                result, out = self.ask([failure, Response(body={"choices": [
                    {"message": {"content": json.dumps(VERDICT)}, "finish_reason": "stop"}]})])
                self.assertEqual(result, VERDICT)
                url, body = self.sent[1]
                self.assertEqual((url, body["model"], body["stream"]), (STRONG["LLM_URL_STRONG"], "codex/sol", False))
                self.assertTrue(ai_review.ROUTE["strong"])
                timed_out = isinstance(failure, urllib.error.URLError) and not isinstance(failure, urllib.error.HTTPError)
                self.assertEqual(ai_review.ROUTE["why"], f"the primary had not started answering within {ai_review.MODEL_STALL}s"
                                 if timed_out else "the primary failed before it started answering")
                self.assertIn("switching to the strong route", out)
                # Once moved, the review stays there: a restate never goes back to the Studio.
                self.ask([Response(body={"choices": [{"message": {"content": "{}"}}]})])
                self.assertEqual(self.sent[2][0], STRONG["LLM_URL_STRONG"])
                self.assertEqual(self.route, "strong route, codex/sol")

    def test_no_first_token_within_the_wait_moves_the_review_and_restores_the_job_alarm(self):
        signal.signal(signal.SIGALRM, ai_review._deadline)
        signal.alarm(100)
        with mock.patch.object(ai_review, "FIRST_TOKEN_WAIT", 1):
            # Real sleeps here: the stalled stream must be interrupted by the first-token alarm.
            responses = iter([Response(answer_stream(), stall=5), Response(body={"choices": [
                {"message": {"content": json.dumps(VERDICT)}, "finish_reason": "stop"}]})])
            with mock.patch.dict(os.environ, STRONG), contextlib.redirect_stdout(io.StringIO()), \
                    mock.patch.object(ai_review.urllib.request, "urlopen", lambda req, timeout: next(responses)):
                started = time.monotonic()
                result = ai_review.ask_model([{"role": "user", "content": "review"}])
        self.assertEqual(result, VERDICT)
        self.assertLess(time.monotonic() - started, 4)
        self.assertEqual(ai_review.ROUTE["why"], "the primary had not started answering within 1s")
        self.assertIsNone(ai_review.FIRST_TOKEN["by"])
        self.assertGreater(signal.alarm(0), 50)

    def test_the_job_deadline_still_wins_over_a_longer_first_token_wait(self):
        signal.signal(signal.SIGALRM, ai_review._deadline)
        signal.alarm(1)
        responses = iter([Response(answer_stream(), stall=5)])
        with mock.patch.dict(os.environ, STRONG), \
                mock.patch.object(ai_review.urllib.request, "urlopen", lambda req, timeout: next(responses)), \
                self.assertRaises(ai_review.Deadline):
            ai_review.ask_model([{"role": "user", "content": "review"}])
        self.assertFalse(ai_review.ROUTE["strong"])

    def test_after_the_first_token_the_primary_owns_the_review(self):
        reset = ConnectionResetError("reset")
        for stream, expected in (([delta(content="{"), reset], ConnectionResetError),
                                 ([delta(content="{"), "data: {bad\n"], ai_review.StreamDropped),
                                 ([delta(content="{"), {"error": {"message": "boom"}}], ai_review.StreamDropped),
                                 ([delta(reasoning="hm"), "data: {bad\n"], ValueError),
                                 ([delta(content="{"), {"choices": [None]}], ai_review.StreamDropped),
                                 ([delta(content="{"), {"choices": [{"delta": {"content": 7}}]}], ai_review.StreamDropped),
                                 ([delta(content="{"), IncompleteRead(b"")], IncompleteRead),
                                 # A verdict with no finish reason and no [DONE] is a dropped stream.
                                 ([delta(content=json.dumps(VERDICT))], ai_review.StreamDropped)):
            with self.subTest(expected=expected):
                self.setUp()
                result, _ = self.ask([Response(stream)])
                self.assertIsInstance(result, expected)
                self.assertEqual(len(self.sent), 1)
                self.assertFalse(ai_review.ROUTE["strong"])

    def test_a_done_marker_ends_the_stream_but_keeps_the_cap_check(self):
        cap = ai_review.MAX_OUTPUT_TOKENS
        stream = [delta(content=json.dumps(VERDICT)), {"choices": [], "usage": {"completion_tokens": cap}},
                  "data: [DONE]\n"]
        result, _ = self.ask([Response(stream)])
        self.assertIsInstance(result, ai_review.CutOff)
        self.setUp()
        result, _ = self.ask([Response([delta(content=json.dumps(VERDICT)), "data: [DONE]\n"])])
        self.assertEqual(result, VERDICT)
        # Nothing after [DONE] is read: a connection dropped there still delivers the verdict.
        self.setUp()
        result, _ = self.ask([Response([delta(content=json.dumps(VERDICT)), "data: [DONE]\n", IncompleteRead(b"")])])
        self.assertEqual(result, VERDICT)

    def test_a_plain_answer_from_a_primary_that_ignores_stream_keeps_the_review(self):
        plain = json.dumps({"choices": [{"message": {"content": json.dumps(VERDICT)}, "finish_reason": "stop"}]})
        result, _ = self.ask([Response([plain + "\n"])])
        self.assertEqual(result, VERDICT)
        self.assertEqual([url for url, _ in self.sent], [PRIMARY["LLM_URL"]])
        self.assertTrue(ai_review.ROUTE["primary_started"])
        self.assertFalse(ai_review.ROUTE["strong"])

    def test_a_restate_after_the_primary_started_stays_on_the_primary(self):
        result, _ = self.ask([Response(answer_stream())])
        self.assertEqual(result, VERDICT)
        # The restate goes to the primary, and its failure is not a reason to move.
        result, _ = self.ask([http(400)], schema={"type": "object"})
        self.assertIsInstance(result, urllib.error.HTTPError)
        self.assertEqual([url for url, _ in self.sent], [PRIMARY["LLM_URL"]] * 2)
        self.assertFalse(ai_review.ROUTE["strong"])
        # A stall after the primary started is #166's stall, not a move.
        result, _ = self.ask([urllib.error.URLError(TimeoutError("timed out"))])
        self.assertIsInstance(result, ai_review.ModelStalled)
        self.assertFalse(ai_review.ROUTE["strong"])

    def test_the_first_token_lifts_the_wait_and_rearms_only_a_job_alarm(self):
        signal.signal(signal.SIGALRM, ai_review._deadline)
        result, _ = self.ask([Response(answer_stream())])
        self.assertEqual(result, VERDICT)
        self.assertEqual(signal.alarm(0), 0)
        self.setUp()
        signal.alarm(100)
        self.ask([Response(answer_stream())])
        self.assertGreater(signal.alarm(0), 50)
        self.assertIsNone(ai_review.FIRST_TOKEN["by"])

    def test_with_too_little_time_left_to_fall_back_the_primary_keeps_the_review(self):
        with mock.patch.object(ai_review, "remaining", lambda: ai_review.STRONG_RESERVE):
            result, _ = self.ask([http(503)])
            self.assertIsInstance(result, urllib.error.HTTPError)
            result, _ = self.ask([Response([": keepalive\n"])])
        self.assertIsInstance(result, ValueError)
        self.assertFalse(ai_review.ROUTE["strong"])

    def test_a_long_prompt_reaches_the_gateway_in_parts_it_accepts(self):
        ai_review.ROUTE["strong"] = True
        big = "x" * (ai_review.STRONG_PART_CHARS * 2 + 5)
        with mock.patch.dict(os.environ, STRONG), contextlib.redirect_stdout(io.StringIO()), \
                mock.patch.object(ai_review.urllib.request, "urlopen", lambda req, timeout: (
                    self.sent.append(json.loads(req.data)),
                    Response(body={"choices": [{"message": {"content": "{}"}}]}))[1]):
            ai_review.ask_model([{"role": "system", "content": "rules"}, {"role": "user", "content": big},
                                 {"role": "user", "content": "short"}])
        system, user, short = self.sent[0]["messages"]
        self.assertEqual(system, {"role": "system", "content": "rules"})
        self.assertEqual([len(p["text"]) for p in user["content"]],
                         [ai_review.STRONG_PART_CHARS, ai_review.STRONG_PART_CHARS, 5])
        self.assertEqual("".join(p["text"] for p in user["content"]), big)
        self.assertEqual(short, {"role": "user", "content": "short"})

    def test_a_busy_gateway_is_waited_out_within_the_deadline(self):
        ai_review.ROUTE["strong"] = True
        ok = Response(body={"choices": [{"message": {"content": json.dumps(VERDICT)}}]})
        result, out = self.ask([http(503, "5"), http(503), http(503, "soon"), http(503, "600"), http(503, "0"), ok])
        self.assertEqual(result, VERDICT)
        self.assertEqual(self.sleeps, [5, 30, 30, 30, 5])
        self.assertIn("strong route busy (HTTP 503, Retry-After '5'); retrying in 5s", out)
        # A value it cannot use is shown, so a misbehaving gateway is visible in the log.
        self.assertIn("strong route busy (HTTP 503, Retry-After 'soon'); retrying in 30s", out)
        no_headers = urllib.error.HTTPError("http://x", 503, "err", None, None)
        self.assertEqual(self.ask([no_headers, ok])[0], VERDICT)

    def test_other_gateway_errors_and_a_late_503_fail_closed(self):
        ai_review.ROUTE["strong"] = True
        for error in (http(502), http(429, "60"), http(403)):
            result, _ = self.ask([error])
            self.assertIs(result, error)
        with mock.patch.object(ai_review, "remaining", lambda: ai_review.STRONG_CALL + 10):
            late = http(503, "15")
            self.assertIs(self.ask([late])[0], late)
        self.assertEqual(self.sleeps, [])


class RiskKinds(unittest.TestCase):
    def test_the_six_kinds_cody_decided_each_with_its_own_label(self):
        kinds = json.loads((ROOT / "risk-kinds.json").read_text())["kinds"]
        self.assertEqual([k["id"] for k in kinds],
                         ["security", "auth", "data-loss", "migration", "backup", "destructive-infra"])
        for kind in kinds:
            self.assertEqual(set(kind), {"id", "label", "meaning"})
            self.assertEqual(kind["label"], "risk:" + kind["id"])
            self.assertTrue(kind["meaning"].strip())
        self.assertEqual(ai_review.risk_labels(), {k["label"] for k in kinds})

    def test_the_rules_point_at_the_file_rather_than_copy_the_list(self):
        rules = (ROOT / "RULES.md").read_text()
        self.assertIn("risk-kinds.json", rules)
        self.assertNotIn("risk:destructive-infra", rules)


PR = {"title": "t", "body": "", "state": "open", "head": {"sha": "abcdef1234567890"}}


class MainRoute(unittest.TestCase):
    def setUp(self):
        ai_review.ROUTE.clear()
        ai_review.ROUTE.update(strong=False, why="")

    def run_main(self, labels, env, risk_file=None):
        statuses, posted, routes = [], [], []

        def api(method, path, data=None, raw=False):
            if method == "POST" and path.startswith("/statuses/"):
                statuses.append(data)
                return {}
            if method != "GET":
                posted.append(data["body"])
                return {}
            return "diff --git a/x b/x\n" if raw else {**PR, "labels": [{"name": n} for n in labels]}

        def ask(messages, schema=None):
            routes.append(ai_review.ROUTE["strong"])
            return VERDICT

        patches = [mock.patch.dict(os.environ, {**ENV, **env, "PR": "7"}),
                   mock.patch.object(ai_review, "api", api),
                   mock.patch.object(ai_review, "pages", lambda path: iter([])),
                   mock.patch.object(ai_review, "repo_rules", lambda: ""),
                   mock.patch.object(ai_review, "ask_model", ask),
                   contextlib.redirect_stdout(io.StringIO())]
        if risk_file:
            patches.append(mock.patch.object(ai_review, "RISK_KINDS", risk_file))
        with contextlib.ExitStack() as stack:
            for p in patches:
                stack.enter_context(p)
            try:
                ai_review.main()
                code = 0
            except SystemExit as e:
                code = e.code
        return code, statuses, posted, routes

    def test_a_risk_label_sends_the_review_to_the_strong_route_and_says_so(self):
        code, statuses, posted, routes = self.run_main(["type:feature", "risk:auth", "risk:backup"], STRONG)
        self.assertEqual((code, routes), (0, [True]))
        self.assertIn("Reviewed on the strong route, codex/sol: the PR is labelled risk:auth, risk:backup.",
                      posted[0])
        self.assertEqual([s["description"] for s in statuses],
                         ["Reviewing [strong route]", "No blocking findings (0 total) [strong route]"])

    def test_an_unlabelled_pr_starts_on_the_primary_and_says_so(self):
        _, statuses, posted, routes = self.run_main(["type:feature"], STRONG)
        self.assertEqual(routes, [False])
        self.assertIn("Reviewed on the primary route, qwen.", posted[0])
        self.assertEqual(statuses[-1]["description"], "No blocking findings (0 total) [primary route]")

    def test_an_owner_without_a_strong_route_reviews_as_before(self):
        _, statuses, posted, routes = self.run_main(["risk:security"], PRIMARY)
        self.assertEqual(routes, [False])
        self.assertNotIn("Reviewed on", posted[0])
        self.assertEqual(statuses[-1]["description"], "No blocking findings (0 total)")

    def test_a_missing_risk_kinds_file_fails_closed(self):
        code, statuses, posted, routes = self.run_main(["risk:auth"], STRONG, risk_file="/nonexistent/risk-kinds.json")
        self.assertIn("review failed closed", code)
        self.assertEqual((statuses[-1]["state"], routes, posted), ("error", [], []))
        self.assertIn("risk-kinds.json: FileNotFoundError", statuses[-1]["description"])
        self.assertNotIn("route]", statuses[-1]["description"])

    def test_the_route_tag_always_fits_the_status(self):
        sent = []
        ai_review.ROUTE["named"] = True
        with mock.patch.dict(os.environ, STRONG), \
                mock.patch.object(ai_review, "api", lambda m, p, body: sent.append(body)):
            ai_review.set_status("abc", "failure", "x" * 200)
        self.assertEqual(len(sent[0]["description"]), 140)
        self.assertTrue(sent[0]["description"].endswith("x [primary route]"))


if __name__ == "__main__":
    unittest.main()
