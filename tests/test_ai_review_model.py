import base64
import contextlib
import errno
import importlib.util
import io
import json
import os
import pathlib
import re
import runpy
import signal
import time
import unittest
import urllib.error
from unittest import mock

import yaml

SCRIPT = pathlib.Path(__file__).resolve().parents[1] / ".forgejo/scripts/ai-review.py"
ENV = {"FORGEJO_URL": "https://forgejo.example", "REPO": "example/rules", "TOKEN": "job", "AI_REVIEW": "required",
       "LLM_URL": "http://llm/v1/chat/completions", "LLM_URL_STRONG": "", "MODEL_STRONG": ""}
with mock.patch.dict(os.environ, ENV):
    # The tests assume the default limits, whatever the caller's shell overrides.
    for name in ("MODEL_DEADLINE_SECONDS", "MODEL_STALL_SECONDS"):
        os.environ.pop(name, None)
    spec = importlib.util.spec_from_file_location("ai_review_model", SCRIPT)
    ai_review = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ai_review)


USAGE = {"prompt_tokens": 9139, "completion_tokens": 23557}


def reply(finish, content, usage=USAGE, choices=None):
    if choices is None:
        choices = [{"finish_reason": finish, "message": {"content": content}}]
    body = {"choices": choices, "usage": usage}
    return mock.MagicMock(__enter__=lambda s: io.BytesIO(json.dumps(body).encode()),
                          __exit__=lambda *a: False)


class AskModel(unittest.TestCase):
    def call(self, finish, content, **kw):
        sent, out = [], io.StringIO()

        def urlopen(req, timeout):
            sent.append(json.loads(req.data))
            return reply(finish, content, **kw)

        env = {"MODEL": "m", "LLM_URL": "http://llm/v1/chat/completions", "LLM_URL_STRONG": "", "MODEL_STRONG": ""}
        with mock.patch.dict(os.environ, env), mock.patch.object(ai_review.urllib.request, "urlopen", urlopen), \
                contextlib.redirect_stdout(out):
            try:
                return ai_review.ask_model([]), sent, out.getvalue()
            except (ValueError, ai_review.CutOff, ai_review.AnswerEndedEarly, IndexError, AttributeError) as e:
                return e, sent, out.getvalue()

    def flaky(self, errors):
        """urlopen that raises each of errors once, then answers; returns (urlopen, calls, sleeps)."""
        calls, sleeps = [], []

        def urlopen(req, timeout):
            calls.append(req)
            if len(calls) <= len(errors):
                raise errors[len(calls) - 1]
            return reply("stop", '{"summary": "ok", "findings": []}')
        return urlopen, calls, sleeps

    def run_flaky(self, errors):
        urlopen, calls, sleeps = self.flaky(errors)
        env = {"MODEL": "m", "LLM_URL": "http://llm/v1/chat/completions", "LLM_URL_STRONG": "", "MODEL_STRONG": ""}
        out = io.StringIO()
        with mock.patch.dict(os.environ, env), mock.patch.object(ai_review.urllib.request, "urlopen", urlopen), \
                mock.patch.object(ai_review.time, "sleep", sleeps.append), contextlib.redirect_stdout(out):
            try:
                result = ai_review.ask_model([])
            except Exception as e:
                result = e
        self.out = out.getvalue()
        return result, calls, sleeps

    def test_name_lookup_failure_then_success_yields_a_verdict(self):
        dns = ai_review.urllib.error.URLError(ai_review.socket.gaierror(-2, "Name or service not known"))
        result, calls, sleeps = self.run_flaky([dns])
        self.assertEqual(result, {"summary": "ok", "findings": []})
        self.assertEqual((len(calls), sleeps), (2, [5]))
        self.assertIn("retrying in 5s", self.out)
        # The retry re-sends the same prompt, not a consumed or empty body.
        self.assertEqual(json.loads(calls[1].data), json.loads(calls[0].data))
        self.assertEqual(json.loads(calls[1].data)["max_tokens"], ai_review.MAX_OUTPUT_TOKENS)

    def test_refused_or_unroutable_connection_is_retried(self):
        refused = ai_review.urllib.error.URLError(ConnectionRefusedError(errno.ECONNREFUSED, "refused"))
        unroutable = ai_review.urllib.error.URLError(OSError(errno.EHOSTUNREACH, "No route to host"))
        result, calls, sleeps = self.run_flaky([refused, unroutable])
        self.assertEqual(result, {"summary": "ok", "findings": []})
        self.assertEqual((len(calls), sleeps), (3, [5, 15]))

    def test_other_os_errors_are_not_retried(self):
        reset = ai_review.urllib.error.URLError(OSError(errno.ECONNRESET, "Connection reset"))
        result, calls, sleeps = self.run_flaky([reset])
        self.assertIs(result, reset)
        self.assertEqual((len(calls), sleeps), (1, []))

    def test_connect_retries_are_bounded_and_fail_closed(self):
        dns = ai_review.urllib.error.URLError(ai_review.socket.gaierror(-2, "Name or service not known"))
        result, calls, sleeps = self.run_flaky([dns] * 10)
        self.assertIsInstance(result, ai_review.urllib.error.URLError)
        self.assertEqual(len(calls), len(ai_review.CONNECT_RETRY_DELAYS) + 1)
        self.assertEqual(sleeps, list(ai_review.CONNECT_RETRY_DELAYS))

    def test_timeouts_and_http_errors_are_not_retried(self):
        timeout = ai_review.urllib.error.URLError(TimeoutError("timed out"))
        http = ai_review.urllib.error.HTTPError("http://llm", 502, "Bad Gateway", {}, None)
        for error in (timeout, http, TimeoutError("read timed out")):
            result, calls, sleeps = self.run_flaky([error])
            if error is http:
                self.assertIs(result, error)
            else:
                # A timeout at the model request is a stall, which keeps the cause.
                self.assertIsInstance(result, ai_review.ModelStalled)
                self.assertIs(result.__cause__, error)
            self.assertEqual((len(calls), sleeps), (1, []))

    def test_requests_the_cap_and_logs_usage(self):
        result, sent, out = self.call("stop", '<think>x</think>{"summary": "ok", "findings": []}')
        self.assertEqual(result, {"summary": "ok", "findings": []})
        self.assertEqual(sent[0]["max_tokens"], ai_review.MAX_OUTPUT_TOKENS)
        self.assertIn('"completion_tokens": 23557', out)
        self.assertIn("finish_reason=stop", out)

    def test_cut_off_answer_fails_closed_and_says_why(self):
        # Even a JSON-looking fragment must not be trusted once the model was cut off.
        result, _, out = self.call("length", '{"summary": "ok", "findings": []}')
        self.assertIsInstance(result, ai_review.CutOff)
        self.assertIn("cut off", str(result))
        self.assertIn("finish_reason=length", out)

    def test_cut_off_keeps_the_end_of_its_reasoning_for_the_retry(self):
        tail = "x" * ai_review.RESTATE_REASONING_CHARS
        choices = [{"finish_reason": "length", "message": {"content": "", "reasoning_content": "early " + tail}}]
        result, _, _ = self.call(None, None, choices=choices)
        self.assertIsInstance(result, ai_review.ReasoningCutOff)
        self.assertEqual(result.raw, {"reasoning": tail})
        # Reasoning left in the content, closed or not, is quoted the same way.
        self.assertEqual(self.call("length", "<think>half a thought")[0].raw, {"reasoning": "<think>half a thought"})
        self.assertIsInstance(self.call("length", "<think>a</think> ")[0], ai_review.ReasoningCutOff)
        self.assertIsNone(self.call("length", "")[0].raw)

    def test_cut_off_mid_answer_is_not_retried(self):
        # A finding already written could be lost by a retry, so these fail closed in main.
        for result in (self.call("length", '<think>a</think>{"summary": "s", "findings": [{"id": "F1"')[0],
                       self.call(None, None, choices=[{"finish_reason": "length"}])[0]):
            self.assertIsInstance(result, ai_review.CutOff)
            self.assertNotIsInstance(result, ai_review.ReasoningCutOff)

    def test_an_answer_that_ended_for_another_reason_is_not_a_verdict(self):
        ok = '{"summary": "ok", "findings": []}'
        for finish in ("content_filter", "error", "tool_calls", ["stop"]):
            result = self.call(finish, ok)[0]
            self.assertIsInstance(result, ai_review.AnswerEndedEarly)
            self.assertIn(json.dumps(finish), str(result))
        self.assertLess(len(str(self.call("x" * 500, ok)[0])), 100)
        # A server that gives no reason is still believed.
        for finish in (None, ""):
            self.assertEqual(self.call(finish, ok, usage=None)[0]["summary"], "ok")

    def test_usage_at_the_cap_counts_as_cut_off_without_a_finish_reason(self):
        cap = USAGE["completion_tokens"]
        ok = '{"summary": "ok", "findings": []}'
        with mock.patch.object(ai_review, "MAX_OUTPUT_TOKENS", cap):
            result, _, _ = self.call(None, ok)
            self.assertIsInstance(result, ai_review.CutOff)
            self.assertIn("cut off", str(result))
            # A server that says it stopped normally is believed.
            self.assertEqual(self.call("stop", ok)[0]["summary"], "ok")
        with mock.patch.object(ai_review, "MAX_OUTPUT_TOKENS", cap + 1):
            self.assertEqual(self.call(None, ok)[0]["summary"], "ok")

    def test_missing_usage_still_parses(self):
        result, _, out = self.call("stop", '{"summary": "ok", "findings": []}', usage=None)
        self.assertEqual(result["summary"], "ok")
        self.assertIn("model usage: {}", out)

    def test_malformed_choices_raise_handled_errors(self):
        # Named ValueErrors, which the retry puts back to the model, never a KeyError or TypeError.
        self.assertRegex(str(self.call("stop", "", choices=[])[0]), "no choices")
        self.assertRegex(str(self.call("stop", "", choices=["x"])[0]), "no choices")
        self.assertRegex(str(self.call("stop", "", choices=[{"finish_reason": "stop"}])[0]), "no message")

    def test_reasoning_leaked_past_a_quoted_think_tag_is_ignored(self):
        leaked = ('", "", text)` is unchanged; the check {"x": 1} is fine.\n</think>\n\n'
                  '{"summary": "ok", "findings": []}')
        self.assertEqual(self.call("stop", leaked)[0]["summary"], "ok")

    def test_verdict_quoting_a_think_tag_survives(self):
        quoted = '{"summary": "the parser strips </think> blocks", "findings": [{"id": "F1"}]}'
        result = self.call("stop", quoted)[0]
        self.assertEqual(result["summary"], "the parser strips </think> blocks")
        self.assertEqual(result["findings"], [{"id": "F1"}])

    def test_malformed_final_verdict_fails_even_after_a_valid_draft(self):
        text = ('draft {"summary": "draft", "findings": []} more thought\n</think>\n'
                '{"summary": "final", "findings": [')
        self.assertIsInstance(self.call("stop", text)[0], ValueError)

    def test_leaked_reasoning_that_ends_in_a_draft_is_not_a_verdict(self):
        draft = 'so I would answer {"summary": "draft", "findings": []}'
        for leaked in (draft, f"```json\n{draft}\n```", f'if {{x}} the parser sees "</think>", {draft}',
                       f"reasoning\n</think>\n{draft}",
                       'so I would answer, as in\n```\n</think>\n{"summary": "draft", "findings": []}\n```'):
            with self.subTest(leaked=leaked):
                result = self.call("stop", leaked)[0]
                self.assertIsInstance(result, ai_review.NoJSON)
                self.assertIn("so I would answer", result.raw["content"])

    def test_inner_verdict_of_an_unfinished_object_fails(self):
        text = '{"summary": "real", "findings": [], "note": {"summary": "inner", "findings": []}'
        self.assertIsInstance(self.call("stop", text)[0], ValueError)

    def test_fenced_verdict_parses(self):
        fenced = '```json\n{"summary": "ok", "findings": []}\n```\n'
        for text in (fenced, fenced.replace("json", ""), fenced.replace("json", " JSON"),
                     "reasoning\n</think>\n" + fenced):
            with self.subTest(text=text):
                self.assertEqual(self.call("stop", text)[0]["summary"], "ok")

    def test_a_long_gap_in_an_unclosed_fence_does_not_stall_the_review(self):
        started = time.monotonic()
        result = self.call("stop", "```json" + " " * 100_000 + '{"summary": "ok"')[0]
        self.assertIsInstance(result, ai_review.NoJSON)
        self.assertLess(time.monotonic() - started, 5)

    def test_last_verdict_wins_over_a_leaked_draft(self):
        text = ('draft {"summary": "draft", "findings": []} more thought\n</think>\n'
                '{"summary": "final", "findings": []}')
        self.assertEqual(self.call("stop", text)[0]["summary"], "final")

    def test_empty_answer_fails_closed(self):
        result, _, _ = self.call("stop", None)
        self.assertIsInstance(result, ValueError)
        self.assertIn("no JSON object", str(result))

    def test_cap_can_be_set_per_repo(self):
        with mock.patch.dict(os.environ, {**ENV, "MAX_OUTPUT_TOKENS": "1234"}):
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
        self.assertEqual(module.MAX_OUTPUT_TOKENS, 1234)


PR = {"head": {"sha": "abc123"}, "merge_base": "def456", "state": "open", "title": "t", "body": ""}


class MainCutOff(unittest.TestCase):
    def test_cut_off_mid_answer_posts_the_cap_status_and_exits(self):
        def api(method, path, data=None, raw=False):
            return "diff --git a/x b/x\n" if raw else PR

        statuses = []
        with (mock.patch.dict(os.environ, {**ENV, "PR": "7"}),
              mock.patch.object(ai_review, "api", api),
              mock.patch.object(ai_review, "pages", lambda path: iter(())),
              mock.patch.object(ai_review, "repo_rules", lambda: ""),
              mock.patch.object(ai_review, "set_status", lambda *a: statuses.append(a)),
              mock.patch.object(ai_review, "ask_model", side_effect=ai_review.CutOff("cut off")),
              self.assertRaises(SystemExit)):
            ai_review.main()
        self.assertEqual(statuses[-1][1], "error")
        self.assertIn("cap mid-answer: split the PR or raise MAX_OUTPUT_TOKENS", statuses[-1][2])


def sse(*chunks):
    lines = [f"data: {json.dumps(c)}\n\n".encode() for c in chunks]
    return mock.MagicMock(__enter__=lambda s: iter([b": keepalive\n", *lines, b"data: [DONE]\n"]),
                          __exit__=lambda *a: False)


class Streaming(unittest.TestCase):
    def ask(self, response):
        sent = []

        def urlopen(req, timeout):
            sent.append((json.loads(req.data), timeout))
            return response

        # Pinned to the primary alone, so a shell that exports a strong route sees the same tests.
        env = {"MODEL": "m", "LLM_URL": "http://llm/v1/chat/completions", "LLM_URL_STRONG": "", "MODEL_STRONG": ""}
        with mock.patch.dict(os.environ, env), mock.patch.object(ai_review.urllib.request, "urlopen", urlopen), \
                mock.patch.dict(ai_review.ROUTE, {"strong": False, "why": ""}, clear=True), \
                contextlib.redirect_stdout(io.StringIO()):
            return ai_review.ask_model([]), sent

    def test_streamed_answer_is_assembled_and_each_read_gets_the_stall_limit(self):
        def delta(**d):
            return {"choices": [{"delta": d, "finish_reason": None}]}

        result, sent = self.ask(sse(
            delta(reasoning_content="thinking"), delta(content='{"summary": "o'), delta(content='k", "findings": []}'),
            {"choices": [{"delta": {}, "finish_reason": "stop"}]}, {"choices": [], "usage": {"completion_tokens": 9}}))
        self.assertEqual(result, {"summary": "ok", "findings": []})
        self.assertEqual((sent[0][0]["stream"], sent[0][1]), (True, ai_review.MODEL_STALL))

    def test_a_stream_that_goes_silent_raises_a_timeout(self):
        def silent():
            yield b'data: {"choices": [{"delta": {"content": "{"}}]}\n'
            raise TimeoutError("timed out")

        response = mock.MagicMock(__enter__=lambda s: silent(), __exit__=lambda *a: False)
        with self.assertRaises(ai_review.ModelStalled):
            self.ask(response)

    def test_a_server_that_ignores_stream_returns_its_plain_body(self):
        body = {"choices": [{"message": {"content": "hi"}, "finish_reason": "stop"}]}
        self.assertEqual(ai_review.read_reply(iter([json.dumps(body).encode() + b"\n"])), body)

    def test_a_stream_chunk_that_is_not_an_object_is_unreadable(self):
        response = mock.MagicMock(__enter__=lambda s: iter([b'data: [1]\n']), __exit__=lambda *a: False)
        with self.assertRaisesRegex(ValueError, "not an object"):
            self.ask(response)

    def test_a_stream_that_hangs_up_without_a_finish_is_unreadable(self):
        line = b'data: {"choices": [{"delta": {"reasoning_content": "hm"}, "finish_reason": null}]}\n'
        with self.assertRaises(ValueError):
            self.ask(mock.MagicMock(__enter__=lambda s: iter([line]), __exit__=lambda *a: False))

    def test_a_stream_that_breaks_after_answer_text_fails_closed(self):
        # A restate could drop a finding the lost text held, so none is asked for.
        text = b'data: {"choices": [{"delta": {"content": "{"}, "finish_reason": null}]}\n'
        for tail in ((), (b'data: {"error": {"message": "boom"}}\n',), (b"data: {bad\n",)):
            response = mock.MagicMock(__enter__=lambda s, t=tail: iter([text, *t]), __exit__=lambda *a: False)
            with self.subTest(tail=tail), self.assertRaises(ai_review.StreamDropped):
                self.ask(response)
        self.assertFalse(issubclass(ai_review.StreamDropped, ai_review.UNREADABLE))

    def test_a_stream_error_is_an_unreadable_answer(self):
        with self.assertRaises(ValueError):
            self.ask(sse({"error": {"message": "overloaded"}}))


class MainFailsClosed(unittest.TestCase):
    def run_main(self, set_status, exits=True, **patches):
        def api(method, path, data=None, raw=False):
            return "diff --git a/x b/x\n" if raw else (PR if method == "GET" else {})

        with (mock.patch.dict(os.environ, {**ENV, "PR": "7"}),
              mock.patch.object(ai_review, "api", patches.pop("api", api)),
              mock.patch.object(ai_review, "pages", lambda path: iter(())),
              mock.patch.object(ai_review, "repo_rules", lambda: ""),
              mock.patch.object(ai_review, "set_status", set_status),
              contextlib.redirect_stdout(io.StringIO()),
              mock.patch.multiple(ai_review, **patches),
              self.assertRaises(SystemExit) if exits else contextlib.nullcontext() as raised):
            ai_review.main()
        return raised.exception if exits else None

    def test_slow_model_hits_the_deadline_and_sets_an_error_status(self):
        statuses = []
        started = time.monotonic()
        self.run_main(lambda *a: statuses.append(a), MODEL_DEADLINE=1, STARTED=started,
                      ask_model=lambda messages: time.sleep(5))
        self.assertLess(time.monotonic() - started, 4)
        self.assertEqual(statuses[-1][1], "error")
        self.assertIn("deadline; re-run when the Studio is idle", statuses[-1][2])
        self.assertEqual(signal.alarm(0), 0)

    def test_deadline_status_names_the_limit(self):
        statuses = []
        self.run_main(lambda *a: statuses.append(a), MODEL_DEADLINE=9000,
                      ask_model=mock.Mock(side_effect=ai_review.Deadline("slow")))
        self.assertIn("passed its 150-minute deadline", statuses[-1][2])

    def test_deadline_counts_from_the_start_and_is_off_before_the_status(self):
        alarms = []
        with mock.patch.object(ai_review.signal, "alarm", side_effect=alarms.append):
            self.run_main(lambda *a: None, MODEL_DEADLINE=600, STARTED=time.monotonic() - 500,
                          ask_model=mock.Mock(side_effect=RuntimeError("x")))
        self.assertTrue(95 <= alarms[0] <= 100, alarms)
        self.assertEqual(alarms[-1], 0)

    def test_deadline_override_cannot_pass_the_job_limit(self):
        for value, expected in (("36000", 9000), ("600", 600)):
            with mock.patch.dict(os.environ, {**ENV, "MODEL_DEADLINE_SECONDS": value}):
                spec = importlib.util.spec_from_file_location("ai_review_deadline", SCRIPT)
                module = importlib.util.module_from_spec(spec)
                spec.loader.exec_module(module)
            self.assertEqual(module.MODEL_DEADLINE, expected)

    def test_slow_review_that_keeps_producing_output_outlives_forty_minutes(self):
        # 50 minutes in, with the default limits: the old 40-minute alarm fires at once.
        statuses = []
        started = time.monotonic() - 50 * 60

        def slow_answer(messages):
            time.sleep(1.5)
            return {"summary": "ok", "findings": []}

        self.run_main(lambda *a: statuses.append(a), exits=False, STARTED=started, ask_model=slow_answer)
        self.assertEqual(statuses[-1][1], "success")
        self.assertEqual(signal.alarm(0), 0)

    def test_a_stalled_read_sets_the_stall_status(self):
        statuses = []
        self.run_main(lambda *a: statuses.append(a), ask_model=mock.Mock(side_effect=ai_review.ModelStalled("x")))
        self.assertEqual(statuses[-1][1], "error")
        self.assertEqual(statuses[-1][2], "Review stalled: no output for 15 minutes; "
                         "re-run when the Studio is idle, or split the PR")

    def test_a_stall_on_the_strong_route_does_not_blame_the_studio(self):
        statuses = []
        with mock.patch.dict(ai_review.ROUTE, {"strong": True}):
            self.run_main(lambda *a: statuses.append(a), ask_model=mock.Mock(side_effect=ai_review.ModelStalled("x")))
        self.assertEqual(statuses[-1][2], "Review stalled: no output for 15 minutes; "
                         "re-run or reply to retry, or split the PR")

    def test_an_answer_ended_early_fails_the_check_without_another_try(self):
        statuses, model = [], mock.Mock(side_effect=ai_review.AnswerEndedEarly("finish_reason"))
        self.run_main(lambda *a: statuses.append(a), ask_model=model)
        self.assertEqual(statuses[-1][1:], ("error", "Review could not run: AnswerEndedEarly; re-run or reply to retry"))
        model.assert_called_once()

    def test_a_forgejo_timeout_is_not_called_a_model_stall(self):
        # A timeout outside the model call, such as fetching the diff, keeps its own diagnosis.
        for error in (TimeoutError("timed out"), ai_review.urllib.error.URLError(TimeoutError("timed out"))):
            def api(method, path, data=None, raw=False, error=error):
                if raw:
                    raise error
                return PR if method == "GET" else {}

            statuses, model = [], mock.Mock()
            self.run_main(lambda *a, out=statuses: out.append(a), api=api, ask_model=model)
            self.assertEqual(statuses[-1][1], "error")
            self.assertTrue(statuses[-1][2].startswith("Review could not run:"), statuses[-1][2])
            model.assert_not_called()

    def test_the_job_limit_leaves_the_script_time_to_post(self):
        wf = yaml.safe_load((SCRIPT.parents[2] / ".forgejo/workflows/review.yml").read_text())
        limit = wf["jobs"]["review"]["timeout-minutes"] * 60
        self.assertGreaterEqual(limit - ai_review.MODEL_DEADLINE, 600)
        # Forgejo's ENDLESS_TASK_TIMEOUT (3 hours unless the instance overrides it) kills a job at
        # its limit whatever timeout-minutes says, so the job must end before that.
        self.assertLess(limit, 180 * 60)

    def test_deadline_is_not_wrapped_by_urllib(self):
        self.assertFalse(issubclass(ai_review.Deadline, OSError))

    def test_deadline_during_the_comment_write_reports_the_deadline(self):
        statuses = []

        def api(method, path, data=None, raw=False):
            if method != "GET":
                raise ai_review.Deadline("slow")
            return "diff --git a/x b/x\n" if raw else PR

        self.run_main(lambda *a: statuses.append(a), MODEL_DEADLINE=9000, api=api,
                      ask_model=mock.Mock(return_value=answer()))
        self.assertIn("deadline", statuses[-1][2])

    def test_bad_comment_response_sets_an_error_status(self):
        statuses = []

        def api(method, path, data=None, raw=False):
            if method != "GET":
                raise json.JSONDecodeError("truncated", "", 0)
            return "diff --git a/x b/x\n" if raw else PR

        self.run_main(lambda *a: statuses.append(a), api=api,
                      ask_model=mock.Mock(return_value=answer()))
        self.assertEqual(statuses[-1][1:], ("error", "Review ran but its comment could not be saved; re-run"))

    def test_unexpected_error_still_sets_an_error_status(self):
        statuses = []
        self.run_main(lambda *a: statuses.append(a), ask_model=mock.Mock(side_effect=RuntimeError("x")))
        self.assertEqual(statuses[-1], ("abc123", "error",
                                        "Review could not run: RuntimeError; re-run or reply to retry"))

    def test_failed_final_status_fails_the_job(self):
        def set_status(sha, state, description):
            if state != "pending":
                raise OSError("forgejo down")

        exit_ = self.run_main(set_status, ask_model=mock.Mock(return_value=answer()))
        self.assertIn("status could not be set", str(exit_.code))


GOOD = {"id": "F1", "file": "x", "line": 3, "severity": "suggestion", "status": "open",
        "title": "good one", "detail": "d", "response": ""}
BAD = {"id": "F5", "file": "x", "line": 3, "severity": "major", "status": "open",
       "title": "bad one", "detail": "d", "response": ""}


def answer(*findings):
    return {"summary": "s", "findings": list(findings)}


class MainReasks(unittest.TestCase):
    """A malformed answer is put back to the model once; a second one fails the check but is shown."""

    def run_main(self, answers, prior=None, comments=None, diff="diff --git a/x b/x\n", sources=None, rules=""):
        posted, statuses, asked = [], [], []
        self.reads = []
        self.schemas = []
        replies = iter(answers)

        def ask(messages, schema=None):
            asked.append(messages)
            self.schemas.append(schema)
            item = next(replies)
            if isinstance(item, Exception):
                raise item
            return item

        def api(method, path, data=None, raw=False):
            if method != "GET":
                posted.append(data["body"])
                return {}
            if path.startswith("/contents/"):
                self.reads.append(path)
                source = (sources or {}).get(path, OSError("unavailable"))
                if isinstance(source, Exception):
                    raise source
                if not isinstance(source, str):
                    return source
                data = source.encode()
                return {"type": "file", "encoding": "base64", "size": len(data),
                        "content": base64.b64encode(data).decode()}
            return diff if raw else PR

        comments = comments or []
        if prior is not None:
            state = base64.b64encode(json.dumps(prior).encode()).decode()
            comments = [{"id": 1, "user": {"login": ai_review.BOT},
                         "body": f"{ai_review.MARKER}\n<!-- ai-review-state {state} -->"}]
        out = io.StringIO()
        with (mock.patch.dict(os.environ, {**ENV, "PR": "7"}),
              mock.patch.object(ai_review, "api", api),
              mock.patch.object(ai_review, "pages", lambda path: iter(comments)),
              mock.patch.object(ai_review, "repo_rules", lambda: rules),
              mock.patch.object(ai_review, "set_status", lambda *a: statuses.append(a)),
              mock.patch.object(ai_review, "ask_model", ask),
              contextlib.redirect_stdout(out)):
            try:
                ai_review.main()
                code = 0
            except SystemExit as e:
                code = e.code
        return code, statuses, posted, asked

    def test_invalid_severity_is_put_back_to_the_model_once(self):
        code, statuses, posted, asked = self.run_main([answer(GOOD, BAD), answer(GOOD, {**BAD, "severity": "blocking",
                                                                                          "line": None})])
        self.assertEqual(len(asked), 2)
        retry = asked[1][-1]["content"]
        self.assertIn("finding F5 has an invalid severity or status", retry)
        self.assertEqual(asked[1][:-1], asked[0])
        self.assertEqual((code, statuses[-1][1]), (0, "success"))
        self.assertIn("good one", posted[0])

    def test_blocking_finding_still_fails_the_check_without_a_retry(self):
        blocker = {**GOOD, "id": "F2", "severity": "blocking"}
        code, statuses, _, asked = self.run_main([answer(blocker)])
        self.assertEqual((code, len(asked), statuses[-1][1:]), (1, 1, ("failure", "1 blocking: F2")))

    def test_an_id_that_is_not_a_string_is_put_back_like_any_other_malformed_finding(self):
        code, statuses, _, asked = self.run_main([answer({**GOOD, "id": {}}), answer(GOOD)])
        self.assertEqual((code, len(asked), statuses[-1][1]), (0, 2, "success"))

    def test_finding_without_an_id_twice_is_named_in_the_comment(self):
        nameless = {k: v for k, v in GOOD.items() if k != "id"}
        code, statuses, posted, _ = self.run_main([answer(nameless), answer(nameless)])
        self.assertEqual((code, statuses[-1][1]), (1, "failure"))
        self.assertIn("finding without an id", posted[0])

    def test_both_errors_and_the_blocking_ids_are_reported(self):
        blocker = {**GOOD, "id": "F2", "severity": "blocking"}
        gone = ValueError("no JSON object in the model's answer")
        _, statuses, posted, _ = self.run_main([gone, answer(blocker, BAD)])
        self.assertIn("F5", posted[0])
        self.assertIn("blocking: F2", statuses[-1][2])
        self.assertNotIn("No findings.", posted[0])

    def test_retry_cut_off_at_its_cap_fails_and_keeps_the_first_answers_findings(self):
        code, statuses, posted, _ = self.run_main([answer(GOOD, BAD), ai_review.CutOff("cut off at 16000")])
        self.assertEqual((code, statuses[-1][1]), (1, "failure"))
        self.assertIn("good one", posted[0])
        self.assertIn("second answer: cut off at 16000", posted[0])

    def test_reasoning_cut_off_at_the_cap_is_retried_under_the_schema(self):
        # A small PR whose review only reasoned until the cap (k8s#2688) passes on the retry.
        cut = ai_review.ReasoningCutOff("cut off at 40000", {"reasoning": "F1 looks real"})
        code, statuses, posted, asked = self.run_main([cut, answer(GOOD)])
        self.assertEqual((code, statuses[-1][1:]), (0, ("success", "No blocking findings (1 total, after a retry)")))
        self.assertEqual(self.schemas, [None, ai_review.ANSWER_SCHEMA])
        note = asked[1][-1]["content"]
        self.assertIn("Review the whole diff again", note)
        self.assertIn("F1 looks real", note)
        self.assertIn("good one", posted[0])

    def test_a_cut_off_with_no_reasoning_is_retried_without_a_quote(self):
        code, _, _, asked = self.run_main([ai_review.ReasoningCutOff("cut off at 40000"), answer()])
        self.assertEqual(code, 0)
        self.assertNotIn("The rejected answer was", asked[1][-1]["content"])

    def test_cut_off_twice_fails_the_check_and_says_why(self):
        code, statuses, posted, _ = self.run_main([ai_review.ReasoningCutOff("cut off at 40000"),
                                                    ai_review.ReasoningCutOff("cut off at 16000")])
        self.assertEqual((code, statuses[-1][1]), (1, "failure"))
        self.assertIn("first answer: cut off at 40000", posted[0])
        self.assertIn("second answer: cut off at 16000", posted[0])

    def test_a_finding_the_retry_leaves_out_still_counts(self):
        blocker = {**GOOD, "id": "F2", "severity": "blocking"}
        code, statuses, posted, _ = self.run_main([answer(blocker, BAD), answer(GOOD)])
        self.assertEqual((code, statuses[-1][1:]), (1, ("failure", "1 blocking: F2")))
        state = json.loads(base64.b64decode(posted[0].split("ai-review-state ")[1].split(" ")[0]))
        self.assertEqual(sorted(f["id"] for f in state), ["F1", "F2"])

    def test_a_finding_restated_by_the_retry_is_taken_from_the_retry(self):
        first = {**GOOD, "title": "first wording"}
        code, _, posted, _ = self.run_main([answer(first, BAD), answer({**GOOD, "title": "second wording"})])
        self.assertEqual(code, 0)
        self.assertIn("second wording", posted[0])
        self.assertNotIn("first wording", posted[0])

    def test_a_finding_the_retry_resolves_stays_resolved(self):
        saved = {**GOOD, "id": "F2", "severity": "blocking"}
        code, statuses, _, _ = self.run_main([answer(BAD), answer({**saved, "status": "resolved"})], prior=[saved])
        self.assertEqual((code, statuses[-1][1]), (0, "success"))

    def test_a_success_after_a_retry_says_so_in_the_status(self):
        _, statuses, _, _ = self.run_main([ValueError("no JSON object in the model's answer"), answer()])
        self.assertEqual(statuses[-1][1:], ("success", "No blocking findings (0 total, after a retry)"))

    def test_a_retry_with_a_bad_server_reply_still_fails_closed(self):
        _, statuses, posted, _ = self.run_main([answer(BAD), KeyError("model")])
        self.assertEqual(statuses[-1][1], "error")
        self.assertEqual(posted, [])

    def test_successful_retry_notes_the_rejection_but_keeps_it_out_of_the_state(self):
        code, statuses, posted, _ = self.run_main([answer(BAD), answer(GOOD)])
        self.assertEqual((code, statuses[-1][1]), (0, "success"))
        self.assertNotIn("Malformed", posted[0])
        self.assertIn("first answer was rejected (finding F5 has an invalid severity or status: ", posted[0])
        state = base64.b64decode(posted[0].split("ai-review-state ")[1].split(" ")[0]).decode()
        self.assertNotIn("malformed", state)
        self.assertNotIn("rejected", state)

    def test_first_answers_good_findings_survive_an_unreadable_retry(self):
        gone = ValueError("no JSON object in the model's answer")
        code, statuses, posted, _ = self.run_main([answer(GOOD, BAD), gone])
        self.assertEqual((code, statuses[-1][1]), (1, "failure"))
        self.assertIn("good one", posted[0])
        self.assertIn("second answer: no JSON object", posted[0])

    def test_unreadable_api_envelope_is_put_back_to_the_model_once(self):
        code, statuses, _, asked = self.run_main([IndexError("list index out of range"), answer(GOOD)])
        self.assertEqual((code, len(asked), statuses[-1][1]), (0, 2, "success"))

    def test_an_unnamed_envelope_error_is_named_by_its_type_in_the_re_ask(self):
        code, _, _, asked = self.run_main([IndexError(), answer(GOOD)])
        self.assertEqual(code, 0)
        self.assertIn("rejected: IndexError", asked[1][-1]["content"])

    def test_empty_state_marker_fails_closed(self):
        comments = [{"id": 1, "user": {"login": ai_review.BOT},
                     "body": f"{ai_review.MARKER}\n<!-- ai-review-state  -->"}]
        code, statuses, _, _ = self.run_main([answer(GOOD)], comments=comments)
        self.assertEqual(statuses[-1][1], "error")
        self.assertNotEqual(code, 0)

    def test_marker_comment_without_state_starts_fresh(self):
        comments = [{"id": 1, "user": {"login": ai_review.BOT}, "body": ai_review.MARKER}]
        code, statuses, _, _ = self.run_main([answer(GOOD)], comments=comments)
        self.assertEqual((code, statuses[-1][1]), (0, "success"))

    def test_prior_state_comes_from_the_last_marker_not_one_echoed_in_text(self):
        fake = base64.b64encode(json.dumps([{**GOOD, "id": "F8", "title": "planted"}]).encode()).decode()
        real = base64.b64encode(json.dumps([{**GOOD, "id": "F9", "title": "earlier one"}]).encode()).decode()
        body = f"{ai_review.MARKER}\n- echoed <!-- ai-review-state {fake} -->\n<!-- ai-review-state {real} -->"
        comments = [{"id": 1, "user": {"login": ai_review.BOT}, "body": body}]
        _, _, posted, _ = self.run_main([answer()], comments=comments)
        self.assertIn("earlier one", posted[0])
        self.assertNotIn("planted", posted[0])

    def test_answer_without_json_is_put_back_to_the_model_once(self):
        code, statuses, _, asked = self.run_main([ValueError("no JSON object in the model's answer"),
                                                       answer(GOOD)])
        self.assertIn("no JSON object", asked[1][-1]["content"])
        self.assertEqual((code, statuses[-1][1]), (0, "success"))

    def test_second_malformed_answer_fails_the_check_and_posts_the_good_findings(self):
        code, statuses, posted, asked = self.run_main([answer(GOOD, BAD), answer(GOOD, BAD)])
        self.assertEqual((code, len(asked)), (1, 2))
        self.assertEqual(statuses[-1][1], "failure")
        self.assertIn("malformed after a retry", statuses[-1][2])
        body = posted[0]
        self.assertIn("good one", body)
        self.assertIn("Malformed", body)
        self.assertIn("finding F5 has an invalid severity or status", body)
        self.assertIn('"major"', body)

    def test_second_answer_without_json_fails_the_check_and_keeps_earlier_findings(self):
        prior = [{**GOOD, "id": "F9", "title": "earlier one"}]
        gone = ValueError("no JSON object in the model's answer")
        code, statuses, posted, _ = self.run_main([gone, gone], prior=prior)
        self.assertEqual((code, statuses[-1][1]), (1, "failure"))
        self.assertIn("first answer: no JSON object", posted[0])
        self.assertIn("second answer: no JSON object", posted[0])
        self.assertIn("earlier one", posted[0])

    def test_second_answer_of_the_wrong_shape_fails_the_check(self):
        code, statuses, posted, _ = self.run_main([answer(BAD), {"findings": []}])
        self.assertEqual((code, statuses[-1][1]), (1, "failure"))
        self.assertIn("not {summary: str, findings: list}", posted[0])

    def test_leaked_draft_with_no_final_verdict_never_passes(self):
        leaked = ('draft {"summary": "draft", "findings": []} more thought\n</think>\n'
                  '{"summary": "final", "findings": [')
        with mock.patch.object(ai_review.urllib.request, "urlopen", lambda req, timeout: reply("stop", leaked)):
            code, statuses, _, _ = self.run_main_real_model()
        self.assertEqual((code, statuses[-1][1]), (1, "failure"))
        self.assertNotIn("success", [s[1] for s in statuses])

    def run_main_real_model(self):
        statuses, posted = [], []

        def api(method, path, data=None, raw=False):
            if method != "GET":
                posted.append(data["body"])
                return {}
            return "diff --git a/x b/x\n" if raw else PR

        with (mock.patch.dict(os.environ, {**ENV, "PR": "7", "MODEL": "m", "LLM_URL": "http://llm/v1"}),
              mock.patch.object(ai_review, "api", api),
              mock.patch.object(ai_review, "pages", lambda path: iter(())),
              mock.patch.object(ai_review, "repo_rules", lambda: ""),
              mock.patch.object(ai_review, "set_status", lambda *a: statuses.append(a)),
              contextlib.redirect_stdout(io.StringIO())):
            try:
                ai_review.main()
                code = 0
            except SystemExit as e:
                code = e.code
        return code, statuses, posted, None


OLD, NEW = "a" * 40, "b" * 40
DIFF = """diff --git a/x.py b/x.py
index 1111111111..2222222222 100644
--- a/x.py
+++ b/x.py
@@ -3,2 +3,2 @@ def f():
 same
-old
+new
"""


class UnchangedInput(unittest.TestCase):
    """A branch updated from main shows the model nothing new, so its last passing review stands."""

    run_main = MainReasks.run_main

    def review(self, sha, answers=(), body=None, *, pr=None, replies=(), env=None, rules="", diff=DIFF):
        """One run on head `sha`, with the marker comment `body` an earlier run left."""
        pr = {**PR, "head": {"sha": sha}, **(pr or {})}
        comments = [*([{"id": 1, "user": {"login": ai_review.BOT}, "body": body}] if body else []),
                    *({"id": 2, "user": {"login": "cody"}, "created_at": "now", "body": r} for r in replies)]
        with mock.patch.dict(globals(), PR=pr, ENV={**ENV, "MODEL": "m", **(env or {})}), \
                mock.patch.object(ai_review, "MAX_DIFF", 5000):
            return self.run_main(answers, comments=comments, diff=diff, rules=rules)

    def passed(self, *findings, **changed):
        code, statuses, posted, _ = self.review(OLD, [answer(*findings)], **changed)
        self.assertEqual((code, statuses[-1][1]), (0, "success"))
        return posted[0]

    def assert_read_again(self, body, **changed):
        _, statuses, posted, asked = self.review(NEW, [answer()], body=body, **changed)
        self.assertEqual(len(asked), 1)
        self.assertTrue(posted[0].startswith(f"{ai_review.MARKER}\n**AI review** of `{NEW[:10]}`: s"))
        self.assertNotIn("nothing it reads has changed", statuses[-1][2])

    def test_a_branch_updated_from_main_keeps_its_passing_review(self):
        body = self.passed(GOOD)
        moved = DIFF.replace("1111111111..2222222222", "3333333333..4444444444")
        code, statuses, posted, asked = self.review(NEW, body=body, diff=moved)
        self.assertEqual((code, asked), (0, []))
        self.assertEqual(statuses[-1], (NEW, "success", "No blocking findings (1 total); nothing it reads has changed since aaaaaaaaaa"))
        # The comment names the new head and keeps every finding and its state.
        self.assertEqual(posted[0], body.replace("`aaaaaaaaaa`", "`bbbbbbbbbb` (read at `aaaaaaaaaa`; nothing it reads has changed since)", 1))
        # The next update still names the commit that was read.
        _, statuses, again, asked = self.review("c" * 40, body=posted[0])
        self.assertEqual(asked, [])
        self.assertIn("of `cccccccccc` (read at `aaaaaaaaaa`;", again[0])
        self.assertIn("since aaaaaaaaaa", statuses[-1][2])

    def test_anything_the_model_reads_brings_a_new_review(self):
        body = self.passed(GOOD)
        for what, changed in {
            "a changed line": {"diff": DIFF.replace("+new", "+newer")},
            "a changed line around it": {"diff": DIFF.replace(" same", " other")},
            "a moved hunk": {"diff": DIFF.replace("@@ -3,2 +3,2", "@@ -9,2 +9,2")},
            "a new mode": {"diff": DIFF.replace("index 1", "old mode 100644\nnew mode 100755\nindex 1")},
            "another file": {"diff": DIFF + DIFF.replace("x.py", "y.py")},
            "the title": {"pr": {"title": "another"}},
            "the description": {"pr": {"body": "No tests: because"}},
            "a reply": {"replies": ["F1 is wrong"]},
            "the rules": {"rules": "a new rule"},
            "the model": {"env": {"MODEL": "other"}},
        }.items():
            with self.subTest(what):
                self.assert_read_again(body, **changed)
        with mock.patch.object(ai_review, "linked_issues", lambda text: "#1 a new decision"), self.subTest("a linked issue"):
            self.assert_read_again(body)
        with mock.patch.object(ai_review, "SYSTEM", "review harder"), self.subTest("the instructions"):
            self.assert_read_again(body)

    def test_a_risk_label_added_since_brings_a_review_on_the_strong_route(self):
        env = {"LLM_URL_STRONG": "http://strong", "MODEL_STRONG": "strong"}
        risky = {"labels": [{"name": "risk:backup"}]}
        body = self.passed(env=env)
        with mock.patch.object(ai_review, "risk_labels", lambda: {"risk:backup"}), \
                mock.patch.dict(ai_review.ROUTE):
            self.assert_read_again(body, env=env, pr=risky)
            self.assertTrue(ai_review.ROUTE["strong"])

    def test_the_status_names_the_route_that_read_it(self):
        env = {"LLM_URL_STRONG": "http://strong", "MODEL_STRONG": "strong"}
        for strong in (True, False):
            with self.subTest(strong=strong), mock.patch.dict(ai_review.ROUTE, strong=False):
                def ask(*a, strong=strong, **kw):
                    ai_review.ROUTE["strong"] = strong  # The primary did not start answering in time.
                    return answer()
                with mock.patch.object(ai_review, "get_result", ask):
                    body = self.passed(env=env)
                self.assertEqual(" strong -->" in body, strong)
                ai_review.ROUTE["strong"] = False
                _, _, again, asked = self.review(NEW, body=body, env=env)
                self.assertEqual((asked, ai_review.ROUTE["strong"]), ([], strong))
                self.assertEqual(" strong -->" in again[0], strong)

    def test_a_binary_file_is_told_apart_by_its_blob(self):
        binary = "diff --git a/i.png b/i.png\nindex 1111111..2222222 100644\nBinary files a/i.png and b/i.png differ\n"
        body = self.passed(diff=binary)
        self.assertEqual(self.review(NEW, body=body, diff=binary)[3], [])
        self.assert_read_again(body, diff=binary.replace("2222222", "3333333"))

    def test_a_change_the_model_is_not_shown_still_brings_a_new_review(self):
        gone = "diff --git a/z b/z\ndeleted file mode 100644\nindex 1111111..0000000\n--- a/z\n+++ /dev/null\n@@ -1,1 +0,0 @@\n-"
        self.assert_read_again(self.passed(diff=gone + "one\n"), diff=gone + "two\n")
        lock = "diff --git a/uv.lock b/uv.lock\nindex 1..2\n--- a/uv.lock\n+++ b/uv.lock\n@@ -0,0 +1,1 @@\n+"
        self.assert_read_again(self.passed(diff=lock + "a" * 6000 + "\n"), diff=lock + "b" * 6000 + "\n")

    def test_the_model_is_told_the_date_and_a_new_day_alone_brings_no_new_review(self):
        with mock.patch.object(ai_review, "today", lambda: "2027-01-01"):
            _, _, posted, asked = self.review(OLD, [answer()])
        self.assertTrue(asked[0][1]["content"].startswith("Today is 2027-01-01 (UTC)."))
        with mock.patch.object(ai_review, "today", lambda: "2027-01-02"):
            self.assertEqual(self.review(NEW, body=posted[0])[3], [])
        with mock.patch.object(ai_review.time, "gmtime", lambda: time.struct_time((2027, 1, 2, 3, 0, 0, 5, 2, 0))):
            self.assertEqual(ai_review.today(), "2027-01-02")

    def test_a_review_that_did_not_pass_is_never_reused(self):
        blocker = {**GOOD, "severity": "blocking", "file": "x.py", "line": 3, "quote": "new"}
        for answers in ([answer(blocker)], [answer(BAD), answer(BAD)]):
            code, statuses, posted, _ = self.review(OLD, answers)
            self.assertEqual((code, statuses[-1][1]), (1, "failure"))
            self.assertIn("\n<!-- ai-review-input none -->\n", posted[0])
            self.assert_read_again(posted[0])

    def test_an_open_blocker_in_the_state_is_never_reused(self):
        body = self.passed(GOOD)
        state = base64.b64encode(json.dumps([{**GOOD, "severity": "blocking", "line": 1}]).encode()).decode()
        body = re.sub(r"ai-review-state \S+", f"ai-review-state {state}", body)
        _, _, _, asked = self.review(NEW, [answer(), answer()], body=body)
        self.assertEqual(len(asked), 1)

    def test_a_marker_quoted_in_the_text_is_not_the_last_review(self):
        good = self.passed()
        line = re.search(r"<!-- ai-review-input \w{64}(?: strong)? -->", good)[0]
        # A comment from before this marker existed, and one whose review did not pass.
        self.assert_read_again(good.replace(line + "\n", "").replace("`: s", f"`: s\n{line}\n<!-- ai-review-state W10= -->", 1))
        self.assert_read_again(good.replace(line, "<!-- ai-review-input none -->").replace("`: s", f"`: s {line}", 1))

    def test_a_comment_with_another_heading_is_read_again(self):
        self.assert_read_again(self.passed().replace("**AI review** of", "**Review** of"))

    def test_only_the_reviewers_own_comment_counts(self):
        body = self.passed()
        with mock.patch.object(ai_review, "BOT", "someone-else"):
            _, _, _, asked = self.review(NEW, [answer()])
        self.assertEqual(len(asked), 1)
        self.assert_read_again(None, replies=[body])


class QuotedFindings(unittest.TestCase):
    run_main = MainReasks.run_main
    head = "/contents/x?ref=abc123"
    old = "/contents/x?ref=def456"
    code = "def first(text):\n    # keep the first field\n    return text.split(',')[0]\n"

    def setUp(self):
        self.blocker = dict(GOOD, severity="blocking", quote="text.split(',')[1]")

    def both(self, source):
        return {self.head: source, self.old: source}

    def test_wrong_index_twice_is_visible_but_does_not_block(self):
        wrong = self.blocker
        code, statuses, posted, asked = self.run_main(
            [answer(wrong.copy()), answer(wrong.copy())], sources=self.both(self.code))
        self.assertEqual((code, statuses[-1][1]), (0, "success"))
        self.assertEqual(self.schemas, [None, ai_review.ANSWER_SCHEMA])
        self.assertEqual(self.reads, [self.head, self.old])
        retry = asked[1][-1]["content"]
        self.assertIn("return text.split(',')[0]", retry)
        self.assertIn("keep the first field", retry)
        self.assertIn("text.split(',')[1]", retry)
        self.assertNotIn("keep the first field", posted[0])
        self.assertIn("(suggestion, `x:3`)", posted[0])
        self.assertIn("Not blocking: the quote", posted[0])

    def test_a_corrected_quote_still_blocks(self):
        fixed = dict(self.blocker, quote="text.split(',')[0]", response="Corrected index")
        code, statuses, posted, asked = self.run_main(
            [answer(self.blocker.copy()), answer(fixed)], sources=self.both(self.code))
        self.assertEqual((code, len(asked), statuses[-1][2]), (1, 2, "1 blocking: F1"))
        self.assertIn("Reviewer: Corrected index", posted[0])

    def test_a_downgraded_quote_must_be_verified_to_block_again(self):
        _, _, posted, _ = self.run_main([answer(self.blocker.copy()), answer()], sources=self.both(self.code))
        prior = json.loads(base64.b64decode(ai_review.STATE_RE.findall(posted[0])[-1]))
        self.assertEqual(prior[0]["severity"], "suggestion")
        code, _, posted, asked = self.run_main([answer(self.blocker.copy()), answer(self.blocker.copy())],
                                               prior=prior, sources=self.both(self.code))
        self.assertEqual((code, len(asked), self.reads), (0, 2, [self.head, self.old]))
        self.assertIn("Not blocking: the quote", posted[0])
        fixed = dict(self.blocker, quote="text.split(',')[0]")
        code, _, _, asked = self.run_main([answer(fixed)], prior=prior, sources=self.both(self.code))
        self.assertEqual((code, len(asked), self.reads), (1, 1, [self.head]))

    def test_a_refused_quote_retry_fails_without_a_third_call(self):
        refused = urllib.error.HTTPError("u", 400, "bad", {}, io.BytesIO(b"schema unsupported"))
        code, statuses, _, asked = self.run_main([answer(self.blocker), refused], sources=self.both(self.code))
        self.assertNotEqual(code, 0)
        self.assertEqual((len(asked), statuses[-1][1]), (2, "error"))
        self.assertIn("400", statuses[-1][2])

    def test_schema_and_quote_share_one_retry_even_if_the_blocker_is_omitted(self):
        code, _, posted, asked = self.run_main([answer(BAD, self.blocker), answer()], sources=self.both(self.code))
        self.assertEqual((code, len(asked)), (0, 2))
        self.assertIn("invalid severity", asked[1][-1]["content"])
        self.assertIn("return text.split(',')[0]", asked[1][-1]["content"])
        self.assertIn("Not blocking: the quote", posted[0])

    def test_quote_retry_cannot_weaken_a_different_blocker(self):
        diff = "diff --git a/x b/x\ndiff --git a/y b/y\n"
        for other in ("other code", TimeoutError()):
            with self.subTest(other=other):
                blocker = dict(GOOD, id="F2", file="y", severity="blocking", quote="other code")
                code, statuses, posted, asked = self.run_main(
                    [answer(self.blocker.copy(), blocker), answer(dict(blocker, severity="suggestion"))],
                    diff=diff, sources={**self.both(self.code), "/contents/y?ref=abc123": other})
                self.assertEqual((code, len(asked), statuses[-1][2]), (1, 2, "1 blocking: F2"))
                self.assertIn("Not blocking: the quote", posted[0])

    def test_omitted_quote_and_multiple_mismatches_share_one_bounded_retry(self):
        blockers = [dict(GOOD, id=f"F{i}", severity="blocking", quote=q)
                    for i, q in enumerate(("", "  ", "splat", "()[9]", None, 123, "!!!!!!!!!!!"))]
        blockers.append(dict(GOOD, id="F9", severity="blocking"))
        source = self.code + "z" * 30000
        code, _, posted, asked = self.run_main([answer(*blockers), answer()], sources=self.both(source))
        self.assertEqual((code, len(asked)), (0, 2))
        self.assertEqual(posted[0].count("Not blocking: the quote"), len(blockers))
        self.assertLess(len(asked[1][-1]["content"]), ai_review.RESTATE_CONTENT_CHARS + 1200)

    def test_whitespace_and_line_drift_preserve_a_blocker(self):
        for source, quote, actual in (
            (self.code, "def  first( text ):\n\t# keep the first field", 1),
            (self.code, "text . split( ',' ) [ 0 ]", 3),
            ("\n" * 100 + self.code, "text.split(',')[0]", 103),
            ("x = 1\n", "x=1", 1), ("  }\n", "}", 1),
            ("return field\n\n\nreturn field", "return field", 4),
        ):
            with self.subTest(source=source):
                f = dict(self.blocker, quote=quote)
                code, _, posted, asked = self.run_main([answer(f)], sources={self.head: source})
                self.assertEqual((code, len(asked)), (1, 1))
                self.assertIn(f"**blocking**, `x:{actual}`", posted[0])

    def test_a_short_quote_found_anywhere_keeps_blocking(self):
        for quote, source, expected in (("a = 0\nb = 1", "a=0\n\n  b=1", 1), ("});\n});\n});", "  });\n });\n});", 1),
                                        ("a = 0", "aa=0", 1), ("a = 0\nb = 1", "a=0\nx\nb=1", 0), ("", "a=0", 0)):
            with self.subTest(quote=quote, source=source):
                f = dict(self.blocker, quote=quote)
                code, _, _, asked = self.run_main([answer(f.copy()), answer(f.copy())], sources=self.both(source))
                self.assertEqual((code, len(asked)), (expected, 1 if expected else 2))

    def test_a_change_without_hunks_still_checks_the_old_version(self):
        diff = "diff --git a/x b/x\nindex 1..2 100644\nBinary files a/x and b/x differ\n"
        for old in (self.blocker["quote"], "binary\0"):
            with self.subTest(old=old):
                code, _, _, asked = self.run_main([answer(self.blocker.copy())], diff=diff,
                                                  sources={self.head: self.code, self.old: old})
                self.assertEqual((code, len(asked)), (1, 1))

    def test_an_unknown_merge_base_keeps_the_blocker(self):
        with mock.patch.dict(PR, {"merge_base": "", "base": {"sha": "def456"}}):
            code, _, _, asked = self.run_main([answer(self.blocker.copy())], sources=self.both(self.code))
        self.assertEqual((code, len(asked), self.reads), (1, 1, [self.head]))

    def test_a_detail_that_is_not_text_still_gets_the_note(self):
        f = dict(self.blocker, detail=["wrong index"])
        code, _, posted, _ = self.run_main([answer(f), answer()], sources=self.both(self.code))
        self.assertEqual(code, 0)
        self.assertIn("Not blocking: the quote", posted[0])

    def test_literal_reasoning_tags_in_a_source_quote_survive_parsing(self):
        quote = 'prompt = "<think>working</think>"'
        raw = '<think>draft {"summary":"ignore me"}</think>\n' + json.dumps(answer(dict(self.blocker, quote=quote)))
        with (mock.patch.dict(os.environ, {**ENV, "MODEL": "m"}),
              mock.patch.object(ai_review.urllib.request, "urlopen", return_value=reply("stop", raw)),
              mock.patch.object(ai_review, "file_lines", return_value=[quote])):
            result = ai_review.get_result([], "diff --git a/x b/x\n", [], PR)
        self.assertEqual(result["findings"], [dict(self.blocker, quote=quote, line=1)])

    def test_rename_checks_each_revision_under_its_own_name(self):
        diff = ("diff --git a/old.py b/new.py\nsimilarity index 90%\nrename from old.py\nrename to new.py\n"
                "--- a/old.py\n+++ b/new.py\n@@ -3 +3 @@\n-return old_value\n+return new_value\n")
        sources = {"/contents/new.py?ref=abc123": "return new_value", "/contents/old.py?ref=def456": "return old_value"}
        for path in ("old.py", "new.py"):
            with self.subTest(path=path):
                f = dict(self.blocker, file=path)
                code, _, posted, asked = self.run_main([answer(f.copy()), answer(f.copy())], diff=diff, sources=sources)
                self.assertEqual((code, len(asked), self.reads), (0, 2, list(sources)))
                self.assertIn("Not blocking: the quote", posted[0])
                code, _, _, asked = self.run_main([answer(dict(f, quote="return old_value"))], diff=diff, sources=sources)
                self.assertEqual((code, len(asked), self.reads), (1, 1, list(sources)))

    def test_renamed_paths_use_git_names_without_patch_separators(self):
        diff = ('diff --git a/old name "b/new\\tname"\nrename from old name\nrename to "new\\tname"\n'
                '--- a/old name\t\n+++ "b/new\\tname"\n@@ -1 +1 @@\n-old\n+new\n')
        sources = {"/contents/new%09name?ref=abc123": "new", "/contents/old%20name?ref=def456": "old"}
        f = dict(self.blocker, file="new\tname", quote="old")
        code, _, _, asked = self.run_main([answer(f)], diff=diff, sources=sources)
        self.assertEqual((code, len(asked), self.reads), (1, 1, list(sources)))

    def test_insertions_can_split_an_old_multiline_quote(self):
        diff = "diff --git a/x b/x\n--- a/x\n+++ b/x\n@@ -1,2 +1,3 @@\n a=0\n+z=2\n b=1\n"
        sources = {self.head: "a=0\nz=2\nb=1", self.old: "a=0\nb=1"}
        f = dict(self.blocker, quote="a=0\nb=1")
        code, _, _, asked = self.run_main([answer(f.copy()), answer(f.copy())], diff=diff, sources=sources)
        self.assertEqual((code, len(asked), self.reads), (1, 1, [self.head, self.old]))

    def test_new_file_has_no_old_version_to_read(self):
        diff = "diff --git a/x b/x\nnew file mode 100644\n--- /dev/null\n+++ b/x\n@@ -0,0 +1 @@\n+new\n"
        code, _, _, asked = self.run_main([answer(self.blocker), answer(self.blocker.copy())],
                                          diff=diff, sources={self.head: "new"})
        self.assertEqual((code, len(asked), self.reads), (0, 2, [self.head]))

    def test_removed_line_and_deleted_file_use_the_old_text(self):
        diff = "diff --git a/x b/x\n--- a/x\n+++ b/x\n@@ -3 +2,0 @@\n-return text.split(',')[1]\n"
        code, _, _, asked = self.run_main([answer(self.blocker.copy())], diff=diff,
                                          sources={self.head: self.code, self.old: self.blocker["quote"]})
        self.assertEqual((code, len(asked)), (1, 1))
        self.assertIn(self.old, self.reads)
        diff = ("diff --git a/x #1 b/x #1\ndeleted file mode 100644\nindex 123abcd..0000000\n"
                "--- a/x #1\t\n+++ /dev/null\n@@ -1 +0,0 @@\n-old text\n")
        wrong = dict(self.blocker, file="x #1")
        old = "/contents/x%20%231?ref=def456"
        code, _, _, asked = self.run_main([answer(wrong), answer(dict(wrong, quote="old text"))],
                                          diff=diff, sources={old: "old text\n"})
        self.assertEqual((code, len(asked), self.reads), (1, 2, [old]))
        self.assertNotIn("old text", asked[0][-1]["content"])
        self.assertIn("old text", asked[1][-1]["content"])

    def test_repeated_distant_matches_cannot_prove_absence_or_correct_the_line(self):
        source = "\n" * 60 + self.blocker["quote"] + "\n" + self.blocker["quote"]
        code, _, posted, asked = self.run_main([answer(self.blocker), answer(self.blocker.copy())],
                                               sources={self.head: source})
        self.assertEqual((code, len(asked)), (1, 2))
        self.assertIn("**blocking**, `x:3`", posted[0])

    def test_retry_cannot_erase_an_ambiguous_match_by_omitting_the_quote(self):
        source = "\n" * 60 + (self.blocker["quote"] + "\n") * 2
        code, _, posted, asked = self.run_main([answer(self.blocker), answer(dict(GOOD, severity="blocking"))],
                                               sources={self.head: source})
        self.assertEqual((code, len(asked)), (1, 2))
        state = json.loads(base64.b64decode(ai_review.STATE_RE.findall(posted[0])[-1]))
        self.assertEqual(state, [self.blocker])
        corrected = dict(self.blocker, line=62)
        code, _, posted, _ = self.run_main([answer(self.blocker), answer(corrected)], sources={self.head: source})
        self.assertEqual(code, 1)
        self.assertIn("**blocking**, `x:62`", posted[0])

    def test_an_unreadable_old_file_keeps_the_blocker_even_when_the_head_does_not_match(self):
        diff = "diff --git a/x b/x\n--- a/x\n+++ b/x\n@@ -3 +3 @@\n-removed line\n+replacement\n"
        code, statuses, _, asked = self.run_main([answer(self.blocker)], diff=diff, sources={self.head: self.code})
        self.assertEqual((code, len(asked), statuses[-1][2]), (1, 1, "1 blocking: F1"))
        self.assertEqual(self.reads, [self.head, self.old])

    def test_no_lookup_with_an_unknown_revision_or_outside_the_repo(self):
        with mock.patch.object(ai_review, "api") as api:
            self.assertIsNone(ai_review.file_lines("x", None))
            self.assertIsNone(ai_review.file_lines("../x", "abc123"))
        api.assert_not_called()

    def test_unreadable_or_incomplete_text_never_downgrades(self):
        file = {"type": "file", "encoding": "base64", "content": "eA==", "size": 1}
        for response in (urllib.error.HTTPError("u", 404, "gone", {}, None), TimeoutError(), {}, None,
                         dict(file, size=40), dict(file, truncated=True), dict(file, type="symlink"),
                         dict(file, content="/w=="), dict(file, content="???"), "binary\0"):
            with self.subTest(response=response):
                code, statuses, _, asked = self.run_main([answer(self.blocker.copy())], sources={self.head: response})
                self.assertEqual((code, len(asked), statuses[-1][2]), (1, 1, "1 blocking: F1"))

    def test_earlier_blockers_with_or_without_quotes_are_never_rechecked(self):
        saved = [dict(GOOD, severity="blocking"), dict(self.blocker, id="F2")]
        code, statuses, _, asked = self.run_main([answer(saved[1])], prior=saved, sources=self.both(self.code))
        self.assertEqual((code, len(asked), self.reads), (1, 1, []))
        self.assertIn("2 blocking", statuses[-1][2])

    def test_a_retry_about_another_quote_cannot_weaken_an_earlier_blocker(self):
        saved = dict(GOOD, id="F2", severity="blocking")
        for second in (dict(saved, line=None), dict(saved, severity="suggestion")):
            with self.subTest(second=second):
                code, statuses, _, asked = self.run_main(
                    [answer(self.blocker.copy(), saved.copy()), answer(self.blocker.copy(), second)],
                    prior=[saved], sources=self.both(self.code))
                self.assertEqual((code, len(asked), statuses[-1][2]), (1, 2, "1 blocking: F2"))

    def test_a_reopened_blocker_survives_a_retry_that_omits_it(self):
        saved = dict(GOOD, id="F2", severity="blocking", status="resolved")
        code, statuses, _, asked = self.run_main(
            [answer(self.blocker.copy(), dict(saved, status="open")), answer(self.blocker.copy())],
            prior=[saved], sources=self.both(self.code))
        self.assertEqual((code, len(asked), statuses[-1][2]), (1, 2, "1 blocking: F2"))

    def test_a_blank_file_has_nothing_to_quote_so_its_blocker_stays(self):
        diff = "diff --git a/x b/x\ndeleted file mode 100644\n--- a/x\n+++ /dev/null\n@@ -1 +0,0 @@\n-\n"
        code, _, _, asked = self.run_main([answer(dict(self.blocker, quote="\n"))], diff=diff, sources={self.old: "\n"})
        self.assertEqual((code, len(asked)), (1, 1))

    def test_closed_pr_skips_the_review_including_all_source_reads(self):
        get = mock.Mock(return_value=io.BytesIO(json.dumps({**PR, "state": "closed"}).encode()))
        with (mock.patch.dict(os.environ, {**ENV, "PR": "7"}),
              mock.patch.object(ai_review.urllib.request, "urlopen", get)):
            runpy.run_path(str(SCRIPT), run_name="__main__")
        get.assert_called_once()
        self.assertTrue(get.call_args.args[0].full_url.endswith("/pulls/7"))

    def test_overlapping_comment_pages_carry_each_prior_comment_only_once(self):
        pages = [[{"id": 1}, {"id": 2}], [{"id": 2}, {"id": 1}]]
        with mock.patch.object(ai_review, "MAX_PAGES", 2):
            self.assertEqual(list(ai_review._iter_pages(lambda i: pages[i - 1], 2)), pages[0])
        with mock.patch.object(ai_review, "MAX_PAGES", 1):
            self.assertEqual(list(ai_review._iter_pages(lambda i: pages[i - 1], 2)), pages[0])


class Restate(unittest.TestCase):
    """The retry restates the first answer under ANSWER_SCHEMA, so its shape cannot be wrong."""

    run_main = MainReasks.run_main

    def test_only_the_retry_is_constrained_to_the_schema(self):
        code, _, _, asked = self.run_main([ai_review.NoJSON({"content": "", "reasoning": ""}), answer(GOOD)])
        self.assertEqual(code, 0)
        self.assertEqual(self.schemas, [None, ai_review.ANSWER_SCHEMA])
        self.assertIn("Restate the review", asked[1][-1]["content"])

    def test_restate_quotes_the_answer_text_and_the_end_of_the_reasoning(self):
        raw = {"content": "F1 is a real bug in x", "reasoning": "long thought ... so the verdict is F1"}
        _, _, _, asked = self.run_main([ai_review.NoJSON(raw), answer(GOOD)])
        self.assertIn("F1 is a real bug in x", asked[1][-1]["content"])
        self.assertIn("so the verdict is F1", asked[1][-1]["content"])

    def test_a_server_error_body_is_put_back_once(self):
        empty = ValueError('model reply has no choices: {"error": "overloaded"}')
        code, statuses, _, asked = self.run_main([empty, answer(GOOD)])
        self.assertEqual((code, len(asked), statuses[-1][1]), (0, 2, "success"))

    def test_a_broken_script_is_an_error_not_a_malformed_answer(self):
        code, statuses, posted, asked = self.run_main([KeyError("MODEL")])
        self.assertEqual((len(asked), statuses[-1][1]), (1, "error"))
        self.assertNotEqual(code, 0)
        self.assertEqual(posted, [])

    def test_long_answers_keep_the_end_of_the_text_and_reasoning(self):
        text = "x" * 20000 + " TEXT VERDICT F1"
        reasoning = "y" * 50000 + " REASONED VERDICT F1"
        raw = {"content": ai_review.clip(text, ai_review.RESTATE_CONTENT_CHARS),
               "reasoning": reasoning[-ai_review.RESTATE_REASONING_CHARS:]}
        _, _, _, asked = self.run_main([ai_review.NoJSON(raw), answer(GOOD)])
        note = asked[1][-1]["content"]
        self.assertIn("TEXT VERDICT F1", note)
        self.assertIn("REASONED VERDICT F1", note)
        self.assertLess(len(note), ai_review.RESTATE_CONTENT_CHARS + ai_review.RESTATE_REASONING_CHARS + 600)

    def test_a_long_parsed_answer_is_clipped_in_the_quote(self):
        huge = {**BAD, "detail": "d" * 30000 + " END"}
        _, _, _, asked = self.run_main([answer(huge), answer(GOOD)])
        note = asked[1][-1]["content"]
        self.assertLess(len(note), ai_review.RESTATE_CONTENT_CHARS + 1200)
        self.assertIn("END", note)

    def test_a_refused_schema_still_reviews_end_to_end(self):
        seen = []

        def ask(messages, schema=None):
            seen.append(schema)
            if len(seen) == 1:
                raise ai_review.NoJSON({"content": "prose", "reasoning": ""})
            if schema:
                raise ai_review.urllib.error.HTTPError("u", 400, "bad", {},
                                                       io.BytesIO(b"response_format unsupported"))
            return answer(GOOD)

        with mock.patch.object(ai_review, "get_result", ai_review.get_result):
            code, statuses, posted = self.main_with(ask)
        self.assertEqual((code, statuses[-1][1]), (0, "success"))
        self.assertEqual(seen, [None, ai_review.ANSWER_SCHEMA, None])
        self.assertIn("first answer was rejected", posted[0])

    def main_with(self, ask):
        posted, statuses = [], []

        def api(method, path, data=None, raw=False):
            if method != "GET":
                posted.append(data["body"])
                return {}
            return "diff --git a/x b/x\n" if raw else PR

        with (mock.patch.dict(os.environ, {**ENV, "PR": "7"}),
              mock.patch.object(ai_review, "api", api),
              mock.patch.object(ai_review, "pages", lambda path: iter(())),
              mock.patch.object(ai_review, "repo_rules", lambda: ""),
              mock.patch.object(ai_review, "set_status", lambda *a: statuses.append(a)),
              mock.patch.object(ai_review, "ask_model", ask),
              contextlib.redirect_stdout(io.StringIO())):
            try:
                ai_review.main()
                code = 0
            except SystemExit as e:
                code = e.code
        return code, statuses, posted

    def refused(self, code, body):
        calls = []

        def ask(messages, schema=None):
            calls.append(schema)
            if schema:
                raise ai_review.urllib.error.HTTPError("u", code, "refused", {}, io.BytesIO(body))
            return answer(GOOD)

        with mock.patch.object(ai_review, "ask_model", ask), contextlib.redirect_stdout(io.StringIO()):
            result = ai_review.restate([], "note")
        return result, calls

    def test_a_server_that_refuses_the_schema_gets_a_free_retry(self):
        for code in (400, 422):
            result, calls = self.refused(code, b'{"error": "response_format json_schema is not supported"}')
            self.assertEqual((result, calls), (answer(GOOD), [ai_review.ANSWER_SCHEMA, None]))

    def test_a_400_for_another_reason_is_not_retried_without_the_schema(self):
        body = b'{"error": "prompt is longer than the context window"}'
        with self.assertRaises(ai_review.urllib.error.HTTPError) as raised:
            self.refused(400, body)
        # main() reads the body again for the status.
        self.assertEqual((raised.exception.code, raised.exception.read()), (400, body))

    def test_a_refused_retry_that_stalls_in_its_body_is_a_model_stall(self):
        for code in (400, 422):
            body = mock.Mock()
            body.read.side_effect = TimeoutError("timed out")
            ask = mock.Mock(side_effect=ai_review.urllib.error.HTTPError("u", code, "refused", {}, body))
            with (mock.patch.object(ai_review, "ask_model", ask),
                  self.assertRaisesRegex(ai_review.ModelStalled, f"HTTP {code}")):
                ai_review.restate([], "note")
            ask.assert_called_once()

    def test_other_http_errors_on_the_retry_still_fail_closed(self):
        def ask(messages, schema=None):
            raise ai_review.urllib.error.HTTPError("u", 502, "bad gateway", {}, None)

        with mock.patch.object(ai_review, "ask_model", ask), self.assertRaises(ai_review.urllib.error.HTTPError):
            ai_review.restate([], "note")

    def test_schema_allows_exactly_what_validate_accepts(self):
        item = ai_review.ANSWER_SCHEMA["properties"]["findings"]["items"]
        self.assertEqual(set(item["properties"]["severity"]["enum"]), {"blocking", "suggestion"})
        self.assertEqual(set(item["properties"]["status"]["enum"]), {"open", "resolved", "withdrawn"})
        self.assertEqual(item["properties"]["quote"], {"type": "string"})
        self.assertIn("id", item["required"])
        pattern = item["properties"]["id"]["pattern"]
        self.assertIsNone(re.search(pattern, "   "))
        self.assertIsNone(re.search(pattern, ""))
        self.assertIsNotNone(re.search(pattern, "F1"))
        self.assertEqual(ai_review.ANSWER_SCHEMA["required"], ["summary", "findings"])
        # A finding the grammar can produce passes validate untouched.
        self.assertEqual(ai_review.validate(answer(GOOD), {"x"}, [])["findings"], [GOOD])


class AskModelSchema(unittest.TestCase):
    def ask(self, message, schema=None):
        sent = []

        def urlopen(req, timeout):
            sent.append(json.loads(req.data))
            return reply(None, None, usage={}, choices=[{"finish_reason": "stop", "message": message}])

        env = {"MODEL": "m", "LLM_URL": "http://llm/v1/chat/completions", "LLM_URL_STRONG": "", "MODEL_STRONG": ""}
        with mock.patch.dict(os.environ, env), mock.patch.object(ai_review.urllib.request, "urlopen", urlopen), \
                contextlib.redirect_stdout(io.StringIO()):
            try:
                return ai_review.ask_model([], schema=schema), sent
            except ValueError as e:
                return e, sent

    def test_a_schema_is_sent_as_a_strict_response_format(self):
        _, sent = self.ask({"content": '{"summary": "s", "findings": []}'}, schema=ai_review.ANSWER_SCHEMA)
        fmt = sent[0]["response_format"]
        self.assertEqual((fmt["type"], fmt["json_schema"]["strict"]), ("json_schema", True))
        self.assertEqual(fmt["json_schema"]["schema"], ai_review.ANSWER_SCHEMA)

    def test_no_schema_sends_no_response_format(self):
        _, sent = self.ask({"content": '{"summary": "s", "findings": []}'})
        self.assertNotIn("response_format", sent[0])

    def test_an_answer_without_json_keeps_its_text_and_reasoning_tail(self):
        reasoning = "x" * (ai_review.RESTATE_REASONING_CHARS + 50) + "THE END"
        e, _ = self.ask({"content": "prose only", "reasoning_content": reasoning})
        self.assertIsInstance(e, ai_review.NoJSON)
        self.assertEqual(str(e), "no JSON object in the model's answer")
        self.assertEqual(e.raw["content"], "prose only")
        self.assertTrue(e.raw["reasoning"].endswith("THE END"))
        self.assertEqual(len(e.raw["reasoning"]), ai_review.RESTATE_REASONING_CHARS)

    def test_a_schema_request_gets_the_smaller_output_cap(self):
        _, sent = self.ask({"content": '{"summary": "s", "findings": []}'}, schema=ai_review.ANSWER_SCHEMA)
        self.assertEqual(sent[0]["max_tokens"], ai_review.RESTATE_OUTPUT_TOKENS)
        _, sent = self.ask({"content": '{"summary": "s", "findings": []}'})
        self.assertEqual(sent[0]["max_tokens"], ai_review.MAX_OUTPUT_TOKENS)

    def test_long_text_keeps_its_start_and_end(self):
        clipped = ai_review.clip("A" + "x" * 10000 + "Z", 100)
        self.assertTrue(clipped.startswith("A") and clipped.endswith("Z"))
        self.assertLess(len(clipped), 120)
        self.assertEqual(ai_review.clip("short", 100), "short")

    def test_a_server_error_body_raises_an_unreadable_error(self):
        sent = []

        def urlopen(req, timeout):
            sent.append(1)
            return mock.MagicMock(__enter__=lambda s: io.BytesIO(b'{"error": "overloaded"}'),
                                  __exit__=lambda *a: False)

        env = {"MODEL": "m", "LLM_URL": "http://llm/v1/chat/completions", "LLM_URL_STRONG": "", "MODEL_STRONG": ""}
        with (mock.patch.dict(os.environ, env), mock.patch.object(ai_review.urllib.request, "urlopen", urlopen),
              self.assertRaisesRegex(ValueError, "no choices")):
            ai_review.ask_model([])


class ValidateFindings(unittest.TestCase):
    def test_strict_still_raises_on_the_first_malformed_finding(self):
        with self.assertRaisesRegex(ValueError, "F5 has an invalid severity"):
            ai_review.validate(answer(GOOD, BAD), {"x"}, [])

    def test_lenient_keeps_the_good_findings_and_names_each_bad_one(self):
        nameless = {"file": "x", "severity": "blocking"}
        result = ai_review.validate(answer(GOOD, BAD, nameless, "text"), {"x"}, [], lenient=True)
        self.assertEqual([f["id"] for f in result["findings"]], ["F1"])
        self.assertEqual(len(result["malformed"]), 3)
        self.assertIn("F5", result["malformed"][0])
        self.assertIn("without an id", result["malformed"][1])

    def test_a_blocking_finding_needs_an_integer_line_not_a_bool(self):
        for line, severity in ((True, "suggestion"), (3.0, "suggestion"), (3, "blocking")):
            f = dict(GOOD, severity="blocking", line=line)
            self.assertEqual(ai_review.validate(answer(f), {"x"}, [])["findings"][0]["severity"], severity, line)

    def test_a_carried_blocker_saved_with_a_bool_line_is_held_to_the_check(self):
        saved = dict(GOOD, id="F9", severity="blocking", line=True)
        kept = dict(GOOD, id="F8", severity="blocking", line=4, file="gone")
        carried = {f["id"]: f for f in ai_review.validate(answer(GOOD), {"x"}, [saved, kept])["findings"]}
        self.assertEqual(carried["F9"]["severity"], "suggestion")
        self.assertEqual(saved["severity"], "blocking")
        self.assertEqual(carried["F8"], kept)

    def test_the_schema_line_is_an_integer_like_validate(self):
        item = ai_review.ANSWER_SCHEMA["properties"]["findings"]["items"]
        self.assertEqual(item["properties"]["line"], {"type": "integer"})


class BoundReplies(unittest.TestCase):
    def test_short_threads_pass_unchanged(self):
        self.assertEqual(ai_review.bound_replies(["a", "b"]), ["a", "b"])
        self.assertEqual(ai_review.bound_replies([]), [])

    def test_a_long_reply_keeps_its_start_and_its_conclusion(self):
        long = "START" + "x" * ai_review.MAX_REPLY_CHARS + "CONCLUSION"
        (only,) = ai_review.bound_replies([long])
        self.assertTrue(only.startswith("START") and only.endswith("CONCLUSION"))
        self.assertIn("[...]", only)
        self.assertLess(len(only), ai_review.MAX_REPLY_CHARS + 10)

    def test_the_oldest_replies_go_first_and_the_total_stays_bounded(self):
        replies = [f"{i}:" + "y" * (ai_review.MAX_REPLY_CHARS - 10) for i in range(20)]
        kept = ai_review.bound_replies(replies)
        self.assertRegex(kept[0], r"^\[\d+ older replies omitted\]$")
        self.assertTrue(kept[-1].startswith("19:"))
        self.assertEqual([r.split(":")[0] for r in kept[1:]],
                         [str(i) for i in range(20 - len(kept) + 1, 20)])
        self.assertLessEqual(sum(map(len, kept[1:])), ai_review.MAX_REPLIES_CHARS)


class MainBoundsDiff(unittest.TestCase):
    run_main = MainReasks.run_main

    def test_a_large_deletion_is_stubbed_and_can_still_anchor_a_finding(self):
        path = "retired patch"
        header = f"diff --git a/{path} b/{path}\ndeleted file mode 100644\nindex 123abcd..0000000\n"
        removal = (f"--- a/{path}\t\n+++ /dev/null\n@@ -1,20000 +0,0 @@\n"
                   + "-old payload\n" * 19_999
                   + "--- a/last line\n\\ No newline at end of file\n")
        edit = "diff --git a/x b/x\n--- a/x\n+++ b/x\n@@ -1 +1 @@\n-before\n+after\n"
        diff = header + removal + edit

        with mock.patch.object(ai_review, "MAX_DIFF", 120_000):
            code, statuses, _, asked = self.run_main([answer()], diff=diff)
            self.assertEqual((code, statuses[-1][1]), (0, "success"))
            reduced = asked[0][1]["content"].split("\n\nDiff:\n", 1)[1]
            self.assertEqual(reduced, header + "[deleted file: 20000 lines removed, contents omitted]\n" + edit)
            self.assertIn(path, ai_review.changed_files(reduced))
            blocker = {**GOOD, "file": path, "severity": "blocking"}
            code, statuses, _, _ = self.run_main([answer(blocker)], diff=diff)
            self.assertEqual((code, statuses[-1][1:]), (1, ("failure", "1 blocking: F1")))

    def test_large_additions_and_edits_still_fail(self):
        for change in (
            "new file mode 100644\n--- /dev/null\n+++ b/x\n@@ -0,0 +1,20000 @@\n" + "+payload\n" * 20_000,
            "--- a/x\n+++ b/x\n@@ -1,20000 +0,0 @@\n" + "-payload\n" * 20_000,
        ):
            with self.subTest(change=change.split("\n", 1)[0]), mock.patch.object(ai_review, "MAX_DIFF", 120_000):
                code, statuses, _, asked = self.run_main([], diff="diff --git a/x b/x\n" + change)
                self.assertEqual((code, statuses[-1][1]), ("diff too large to review", "failure"))
                self.assertEqual(asked, [])

    LOCK = "diff --git a/{0} b/{0}\nindex 123abcd..456ef01 100644\n--- a/{0}\n+++ b/{0}\n@@ -1,2 +1,20000 @@\n"
    CODE = "diff --git a/x b/x\n--- a/x\n+++ b/x\n@@ -1 +1 @@\n-before\n+after\n"

    def test_a_diff_oversized_only_by_a_lockfile_is_reviewed_without_it(self):
        header = self.LOCK.format("sub dir/uv.lock")
        diff = header + "-old\n" + "+payload\n" * 20_000 + self.CODE
        with mock.patch.object(ai_review, "MAX_DIFF", 120_000):
            code, statuses, posted, asked = self.run_main([answer()], diff=diff)
        self.assertEqual((code, statuses[-1][1]), (0, "success"))
        self.assertEqual(asked[0][1]["content"].split("\n\nDiff:\n", 1)[1],
                         header.partition("@@ ")[0]
                         + "[lockfile: 20000 lines added, 1 removed, contents omitted]\n" + self.CODE)
        self.assertIn("Not read, because the diff is over the size limit: `sub dir/uv.lock`.", posted[-1])

    def test_a_lockfile_that_fits_is_still_read(self):
        diff = self.LOCK.format("uv.lock") + "+payload\n" + self.CODE
        code, _, posted, asked = self.run_main([answer()], diff=diff)
        self.assertEqual(code, 0)
        self.assertTrue(asked[0][1]["content"].endswith(diff))
        self.assertNotIn("Not read", posted[-1])

    def test_only_lockfile_lines_are_left_out_of_an_oversized_diff(self):
        body = "+payload\n" * 20_000
        renamed = ("diff --git a/evil.py b/uv.lock\nsimilarity index 50%\nrename from evil.py\nrename to uv.lock\n"
                   "--- a/evil.py\n+++ b/uv.lock\n@@ -1 +1,20000 @@\n")
        # Git leaves spaces unquoted, so this rename's header reads like one path on both sides.
        disguised = ("diff --git a/a.py b/uv.lock b/a.py b/uv.lock\nsimilarity index 50%\nrename from a.py\n"
                     "rename to uv.lock b/a.py b/uv.lock\n--- a/a.py\n+++ b/uv.lock b/a.py b/uv.lock\n@@ -1 +1,20000 @@\n")
        script = self.LOCK.format("tools/uv.lock").replace("100644", "100755")
        new_script = ("diff --git a/uv.lock b/uv.lock\nnew file mode 100755\nindex 0000000..456ef01\n"
                      "--- /dev/null\n+++ b/uv.lock\n@@ -0,0 +1,20000 @@\n")
        # A line of an ordinary file that looks like a lockfile's header starts with "+", so it is content.
        crafted = self.LOCK.format("x.py") + "+" + self.LOCK.format("uv.lock").replace("\n", "\n+")[:-1]
        for name, head in (("code", self.LOCK.format("x.py")), ("near name", self.LOCK.format("my-uv.lock")),
                           ("folder", self.LOCK.format("uv.lock/x.py")), ("rename", renamed), ("crafted", crafted),
                           ("disguised rename", disguised), ("script", script), ("new script", new_script),
                           ("workflow", self.LOCK.format(".forgejo/workflows/pnpm-lock.yaml"))):
            with self.subTest(name), mock.patch.object(ai_review, "MAX_DIFF", 120_000):
                self.assertEqual(ai_review.stub_lockfiles(head + body), (head + body, []))
                code, statuses, _, asked = self.run_main([], diff=head + body)
                self.assertEqual((code, statuses[-1][1], asked), ("diff too large to review", "failure", []))

    def test_empty_and_binary_deletions_keep_their_quoted_paths(self):
        empty = 'diff --git "a/empty\\tfile" "b/empty\\tfile"\ndeleted file mode 100644\n'
        binary = ('diff --git "a/\\303\\251.bin" "b/\\303\\251.bin"\ndeleted file mode 100644\n'
                  'index 123abcd..0000000\n')
        diff = empty + binary + "Binary files a/é.bin and /dev/null differ\n"
        reduced = ai_review.stub_deletions(diff)
        self.assertEqual(reduced, empty + "[deleted file: 0 lines removed, contents omitted]\n"
                         + binary + "[deleted file: binary contents omitted]\n")
        self.assertEqual(ai_review.changed_files(reduced), {"empty\tfile", "é.bin"})

    def test_crafted_diff_markers_in_additions_and_context_are_not_stubbed(self):
        following = (
            "diff --git a/real.py b/real.py\nnew file mode 100644\nindex 0000000..1234567\n"
            "--- /dev/null\n+++ b/real.py\n@@ -0,0 +1 @@\n+real addition\n"
        )
        added_markers = (
            "diff --git a/evil.txt b/evil.txt\nnew file mode 100644\nindex 0000000..abcdef1\n"
            "--- /dev/null\n+++ b/evil.txt\n@@ -0,0 +1,3 @@\n"
            "+diff --git a/fake b/fake\n+deleted file mode 100644\n+secret payload\n"
        )
        context_markers = (
            "diff --git a/doc.md b/doc.md\nindex 1234567..abcdef1 100644\n"
            "--- a/doc.md\n+++ b/doc.md\n@@ -1,2 +1,3 @@\n"
            " diff --git a/fake b/fake\n deleted file mode 100644\n+secret payload\n"
        )
        for name, section in (("added", added_markers), ("context", context_markers)):
            with self.subTest(kind=name):
                diff = section + following
                self.assertEqual(ai_review.stub_deletions(diff), diff)
        # Defense in depth: even a deleted-file section carrying a "+" line is never stubbed.
        for name, bad in (
            ("hunk_plus", ("diff --git a/x b/x\ndeleted file mode 100644\n"
                           "--- a/x\n+++ /dev/null\n@@ -1 +1 @@\n-old\n+added\n")),
            ("header_plus", ("diff --git a/x b/x\ndeleted file mode 100644\n"
                             "--- a/x\n+++ b/x\n@@ -1 +0,0 @@\n-old\n")),
            ("no_hunk_plus", "diff --git a/x b/x\ndeleted file mode 100644\n+added\n"),
            ("binary_plus", ("diff --git a/x b/x\ndeleted file mode 100644\n"
                             "Binary files a/x and /dev/null differ\n+added\n")),
        ):
            with self.subTest(defense=name):
                self.assertEqual(ai_review.stub_deletions(bad), bad)

    def test_typechange_keeps_added_section_and_fails_when_oversized(self):
        deleted_link = (
            "diff --git a/link b/link\ndeleted file mode 120000\nindex 123abcd..0000000\n"
            "--- a/link\n+++ /dev/null\n@@ -1 +0,0 @@\n-target\n\\ No newline at end of file\n"
        )
        added_file = (
            "diff --git a/link b/link\nnew file mode 100644\nindex 0000000..def4567\n"
            "--- /dev/null\n+++ b/link\n@@ -0,0 +1,20000 @@\n" + "+payload\n" * 20_000
        )
        diff = deleted_link + added_file
        reduced = ai_review.stub_deletions(diff)
        self.assertEqual(
            reduced,
            "diff --git a/link b/link\ndeleted file mode 120000\nindex 123abcd..0000000\n"
            "[deleted file: 1 lines removed, contents omitted]\n" + added_file,
        )
        with mock.patch.object(ai_review, "MAX_DIFF", 120_000):
            code, statuses, _, asked = self.run_main([], diff=diff)
            self.assertEqual((code, statuses[-1][1]), ("diff too large to review", "failure"))
            self.assertEqual(asked, [])

    def test_rename_and_mode_change_are_not_stubbed(self):
        rename = (
            "diff --git a/old.py b/new.py\nsimilarity index 90%\n"
            "rename from old.py\nrename to new.py\nindex 123abcd..456ef01 100644\n"
            "--- a/old.py\n+++ b/new.py\n@@ -1 +1 @@\n-old\n+new\n"
        )
        mode_change = (
            "diff --git a/script.sh b/script.sh\nold mode 100644\nnew mode 100755\n"
        )
        self.assertEqual(ai_review.stub_deletions(rename + mode_change), rename + mode_change)


class MainBoundsReplies(unittest.TestCase):
    run_main = MainReasks.run_main

    def test_the_prompt_carries_only_the_newest_replies_within_the_bound(self):
        comments = [{"user": {"login": "maintainer"}, "created_at": f"t{i}",
                     "body": f"reply {i} " + "z" * ai_review.MAX_REPLY_CHARS} for i in range(20)]
        code, _, _, asked = self.run_main([answer(GOOD)], comments=comments)
        self.assertEqual(code, 0)
        prompt = asked[0][1]["content"]
        section = prompt.split("Replies on the PR, oldest first:\n", 1)[1].split("\n\nDiff:\n", 1)[0]
        self.assertIn("older replies omitted", section)
        self.assertIn("reply 19 ", section)
        self.assertNotIn("reply 0 ", section)
        self.assertLess(len(section), ai_review.MAX_REPLIES_CHARS + 500)


class MainBoundsTheDescription(unittest.TestCase):
    run_main = MainReasks.run_main

    def test_a_megabyte_description_is_clipped_and_keeps_its_end(self):
        body = "release notes " + "n" * 1_000_000 + " closing line"
        with mock.patch.dict(PR, {"body": body}):
            code, _, _, asked = self.run_main([answer(GOOD)])
        self.assertEqual(code, 0)
        prompt = asked[0][1]["content"]
        section = prompt.split("PR #7: t\n\n", 1)[1].split("\n\nLinked issues", 1)[0]
        self.assertLess(len(section), ai_review.MAX_BODY_CHARS + 50)
        self.assertTrue(section.startswith("release notes "))
        self.assertTrue(section.endswith(" closing line"))
        self.assertIn("[...]", section)

    def test_issue_references_are_read_from_the_whole_description(self):
        body = "n" * 1_000_000 + " Refs #9"
        seen = []
        with (mock.patch.dict(PR, {"body": body}),
              mock.patch.object(ai_review, "linked_issues", lambda b: seen.append(b) or "none named")):
            code, _, _, _ = self.run_main([answer(GOOD)])
        self.assertEqual(code, 0)
        self.assertEqual(seen, [body])

    def test_an_http_refusal_names_its_code_and_message_in_the_status(self):
        refusal = urllib.error.HTTPError("http://model/v1", 400, "Bad Request", {},
                                         io.BytesIO(b'{"error": "context length exceeded"}'))
        code, statuses, _, _ = self.run_main([refusal])
        self.assertEqual(code, "review failed closed: HTTP Error 400: Bad Request")
        state, description = statuses[-1][1], statuses[-1][2]
        self.assertEqual(state, "error")
        self.assertIn("HTTP 400", description)
        self.assertIn("context length exceeded", description)

    def test_a_refusal_whose_body_stalls_still_posts_its_status(self):
        class Stalling(io.RawIOBase):
            def read(self, n=-1):
                # What the bounding alarm raises when the body does not arrive in time.
                raise ai_review.Deadline("body stalled")

        alarms = []
        real_alarm = ai_review.signal.alarm
        refusal = urllib.error.HTTPError("http://model/v1", 503, "busy", {}, Stalling())
        with mock.patch.object(ai_review.signal, "alarm", lambda n: alarms.append(n) or real_alarm(0)):
            _, statuses, _, _ = self.run_main([refusal])
        self.assertEqual(statuses[-1][1], "error")
        self.assertIn("HTTP 503", statuses[-1][2])
        self.assertEqual(alarms[-2:], [30, 0])


class ReviewWorkflow(unittest.TestCase):
    # The job repos call (#78); their ai-review.yml only calls it.
    TEXT = (SCRIPT.parents[1] / "workflows/review.yml").read_text()

    def test_the_job_skips_the_same_login_the_script_treats_as_its_own(self):
        skipped = re.search(r"comment\.user\.login != '([^']+)'", self.TEXT).group(1)
        configured = re.search(r"(?m)^ +BOT_LOGIN: (\S+)$", self.TEXT).group(1)
        self.assertEqual(skipped, configured)
        # The script's own default (read from its source, so an ambient BOT_LOGIN cannot interfere),
        # so a shared typo in both cannot pass.
        default = re.search(r'os\.environ\.get\("BOT_LOGIN", "([^"]+)"\)', SCRIPT.read_text()).group(1)
        self.assertEqual(configured, default)

    def test_the_checkout_is_the_base_commit_without_saved_credentials(self):
        step = re.search(r"(?ms)uses: actions/checkout@\S+.*?(?=\n      - )", self.TEXT).group(0)
        self.assertIn("ref: ${{ github.sha }}", step)
        self.assertIn("persist-credentials: false", step)


class ManifestPolicy(unittest.TestCase):
    """AI_REVIEW and AI_REVIEW_EXEMPT come from the owner's manifest (#136)."""

    EXEMPT = (("AI_REVIEW", "exempt"), ("AI_REVIEW_EXEMPT", "acme/k8s#976"))

    def run_main(self, policy, state=None, **patches):
        statuses = []
        model = mock.Mock(return_value={"findings": []})
        env = {k: v for k, v in {**ENV, "PR": "7", **dict(policy)}.items() if v is not None}
        with (mock.patch.dict(os.environ, env, clear=True),
              mock.patch.object(ai_review, "api", lambda method, path, data=None, raw=False: PR),
              mock.patch.object(ai_review, "set_status", lambda *a: statuses.append(a)),
              mock.patch.object(ai_review, "ask_model", model),
              mock.patch.object(ai_review, "exemption_state", patches.pop("exemption_state",
                                                                          mock.Mock(return_value=state))),
              contextlib.redirect_stdout(io.StringIO())):
            try:
                ai_review.main()
                code = None
            except SystemExit as e:
                code = e.code
        return statuses, model, code

    def test_an_exempt_owner_passes_and_names_the_issue_without_asking_the_model(self):
        statuses, model, code = self.run_main(self.EXEMPT, "open")
        self.assertIsNone(code)
        model.assert_not_called()
        self.assertEqual(statuses, [("abc123", "success",
                                     "Not reviewed: the owner's manifest exempts AI review until acme/k8s#976")])

    def test_an_exemption_whose_issue_closed_fails_and_asks_for_the_review_back(self):
        statuses, model, code = self.run_main(self.EXEMPT, "closed")
        self.assertTrue(code)
        model.assert_not_called()
        expected = ("The AI review exemption cites acme/k8s#976, which is closed: "
                    "turn AI review on in the owner's manifest")
        self.assertEqual(statuses, [("abc123", "failure", expected)])

    def test_an_exemption_this_repo_cannot_read_fails_closed(self):
        statuses, _, code = self.run_main(self.EXEMPT, None)
        self.assertTrue(code)
        self.assertEqual(statuses[-1][1], "error")
        self.assertIn("which this repo cannot read: cite an issue every repo can read", statuses[-1][2])

    def test_a_failed_issue_lookup_fails_closed(self):
        statuses, _, code = self.run_main(self.EXEMPT, exemption_state=mock.Mock(side_effect=OSError("down")))
        self.assertTrue(code)
        self.assertEqual(statuses, [("abc123", "error",
                                     "Could not check the issue the AI review exemption cites: OSError")])

    def lookup(self, answers, read_token="reader"):
        """exemption_state against a fake server: answers maps a token to a state or an HTTP code."""
        seen = []

        def urlopen(req, timeout):
            token = req.get_header("Authorization").split()[1]
            seen.append((req.full_url, token))
            answer = answers[token]
            if isinstance(answer, int):
                raise urllib.error.HTTPError(req.full_url, answer, "x", {}, io.BytesIO(b""))
            body = {"state": "open", "pull_request": {"merged": False}} if answer == "pr" else {"state": answer}
            return contextlib.nullcontext(io.BytesIO(json.dumps(body).encode()))

        env = {**ENV, "ISSUE_READ_TOKEN": read_token} if read_token else ENV
        with mock.patch.dict(os.environ, env, clear=True), mock.patch.object(ai_review.urllib.request, "urlopen", urlopen):
            return ai_review.exemption_state("acme/k8s#976"), seen

    def test_the_lookup_reads_the_cited_issue_with_the_job_token_first(self):
        state, seen = self.lookup({"job": "open"})
        self.assertEqual(state, "open")
        self.assertEqual(seen, [("https://forgejo.example/api/v1/repos/acme/k8s/issues/976", "job")])

    def test_the_lookup_falls_back_to_the_issue_reader(self):
        self.assertEqual(self.lookup({"job": 404, "reader": "closed"})[0], "closed")

    def test_an_issue_neither_token_can_see_is_unreadable(self):
        self.assertIsNone(self.lookup({"job": 403, "reader": 404})[0])
        self.assertIsNone(self.lookup({"job": 404}, read_token=None)[0])

    def test_an_open_pull_request_is_no_issue_to_cite(self):
        self.assertEqual(self.lookup({"job": "pr"})[0], "a pull request, not an issue")

    def test_a_server_error_is_not_taken_for_a_hidden_issue(self):
        with self.assertRaises(urllib.error.HTTPError):
            self.lookup({"job": 500})

    def test_no_policy_or_an_unknown_one_fails_closed(self):
        for policy in ({"AI_REVIEW": None}, {"AI_REVIEW": "off"}, {"AI_REVIEW": "exempt", "AI_REVIEW_EXEMPT": ""},
                       {"AI_REVIEW": "exempt", "AI_REVIEW_EXEMPT": None}):
            with self.subTest(policy=policy):
                statuses, model, code = self.run_main(policy)
                self.assertTrue(code)
                model.assert_not_called()
                self.assertEqual(statuses, [("abc123", "error",
                                             "No AI review policy from the owner's .project-rules manifest")])

    def test_a_required_review_without_a_model_endpoint_fails_closed(self):
        # LLM_URL is the owner's Actions variable (#168): unset, the review errors rather than pass.
        for url in ({"LLM_URL": None}, {"LLM_URL": ""}):
            with self.subTest(url=url):
                statuses, model, code = self.run_main({"AI_REVIEW": "required", **url})
                self.assertTrue(code)
                model.assert_not_called()
                self.assertEqual(statuses, [("abc123", "error",
                                             "No model endpoint: the owner's Actions variable LLM_URL is not set")])


if __name__ == "__main__":
    unittest.main()
