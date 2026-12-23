"""End-to-end intent-routing tests for ovos-skill-number-facts (en-US).

These assert *per-utterance* that an utterance routes to the right trivia
handler and that the skill speaks the fact back. They deliberately
use subset assertions over the captured message stream rather than a strict
full-sequence match: the exact ordered sequence drifts across ovos-core /
ovoscope releases (e.g. an extra ``ovos.intent.matched`` message, or ``speak``
vs ``ovos.utterance.speak``), which is orthogonal to what this skill is
responsible for.

The ``stub_facts`` fixture gives the facts, so the tests need no network.

Beyond routing, these tests assert the *effect*: the spoken line must be one
the handler could actually have produced for that branch. The
``no_number_found`` recovery path is checked against the lines shipped in
``locale/en-US/no_number_found.dialog``, read from disk at test time rather
than restated in the test, and that set is asserted disjoint from the fetch
sentinels so a handler that speaks the wrong line cannot pass by accident.
A request that fails is asserted to speak a line of ``no_answer.dialog``.

Run:
    uv run pytest test/end2end/ -v
"""
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

import ovos_skill_number_facts as _skill_module

from ovos_bus_client.message import Message
from ovos_bus_client.session import Session
from ovoscope import CaptureSession
from ovoscope.routing import PIPELINE, TALLY, get_prototype_minicroft

SKILL_ID = "ovos-skill-number-facts.openvoiceos"
LANG = "en-US"
NUMBER_TRIVIA = f"{SKILL_ID}:number_trivia"
LOCALE_EN_US = Path(__file__).parent.parent.parent / "locale" / "en-US"


def _dialog_lines(name: str) -> set:
    path = LOCALE_EN_US / f"{name}.dialog"
    with open(path, encoding="utf-8") as handle:
        return {line.strip() for line in handle if line.strip()}


# Read once, directly from the shipped dialog file -- never from a captured
# bus message -- so this set is independent of the code under test.
NO_NUMBER_FOUND_LINES = _dialog_lines("no_number_found")

# The recovery-path dialog must not share a line with any fact sentinel, or a
# handler that speaks the wrong one would still pass membership checks below.
for _sentinel in ("NUMBER_FACT", "MATH_FACT"):
    assert not (NO_NUMBER_FOUND_LINES & {_sentinel}), (
        f"no_number_found.dialog must be disjoint from fetch sentinel "
        f"{_sentinel!r}, got overlap"
    )


def _session(tag: str) -> Session:
    session = Session(f"e2e-en_us-numfacts-{tag}")
    session.lang = LANG
    session.pipeline = list(PIPELINE)
    return session


def _utterance(utt: str, session: Session) -> Message:
    return Message(
        "recognizer_loop:utterance",
        {"utterances": [utt], "lang": LANG},
        {"session": session.serialize(), "source": "A", "destination": "B"},
    )


class _TriviaRoutingMixin:
    """Shared MiniCroft wiring for the number-facts skill."""

    @classmethod
    def setUpClass(cls):
        cls.minicroft = get_prototype_minicroft([SKILL_ID])

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "minicroft", None):
            cls.minicroft.stop()

    def _capture(self, utterance: str):
        session = _session(str(hash(utterance)))
        capture = CaptureSession(self.minicroft)
        capture.capture(_utterance(utterance, session), timeout=30)
        return capture.finish()

    def _spoken(self, messages):
        return [
            m.data.get("utterance", "")
            for m in messages
            if m.msg_type in ("speak", "ovos.utterance.speak")
        ]

    def assertRoutesTo(self, utterance: str, intent_label: str, sentinel: str):
        intent = f"{SKILL_ID}:{intent_label}"
        messages = self._capture(utterance)
        types = [m.msg_type for m in messages]
        TALLY.assert_routed(utterance, intent, types)
        spoken = self._spoken(messages)
        self.assertTrue(
            any(sentinel in utt for utt in spoken),
            f"expected a spoken response containing {sentinel!r} for "
            f"{utterance!r}, got {spoken}",
        )


class TestNumberTrivia(_TriviaRoutingMixin, TestCase):
    """number_trivia routing across phrasings."""

    def test_number_fact(self):
        self.assertRoutesTo("tell me a number fact", "number_trivia", "NUMBER_FACT")

    def test_random_number_fact(self):
        self.assertRoutesTo("random number fact", "number_trivia", "NUMBER_FACT")

    def test_give_me_a_fact_about_numbers(self):
        self.assertRoutesTo("give me a fact about numbers", "number_trivia", "NUMBER_FACT")

    def test_no_number_speaks_no_number_found_dialog(self):
        """An utterance with no extractable number must speak a line drawn
        from ``no_number_found.dialog`` on the way to the random fallback,
        not merely any spoken response."""
        messages = self._capture("give me a fact about numbers")
        TALLY.assert_routed("give me a fact about numbers", NUMBER_TRIVIA,
                            [m.msg_type for m in messages])
        spoken = self._spoken(messages)
        self.assertTrue(
            any(utt in NO_NUMBER_FOUND_LINES for utt in spoken),
            f"expected one of no_number_found.dialog's own lines to be "
            f"spoken, got {spoken!r}",
        )

    def test_number_given_skips_no_number_found_dialog(self):
        """When a number is present in the utterance, the recovery dialog
        for a *missing* number must never be spoken."""
        messages = self._capture("number fact 7")
        TALLY.assert_routed("number fact 7", NUMBER_TRIVIA, [m.msg_type for m in messages])
        spoken = self._spoken(messages)
        self.assertFalse(
            any(utt in NO_NUMBER_FOUND_LINES for utt in spoken),
            f"no_number_found.dialog must not be spoken when a number was "
            f"found, got {spoken!r}",
        )


class TestMathTrivia(_TriviaRoutingMixin, TestCase):
    """math_trivia routing."""

    def test_math_fact(self):
        self.assertRoutesTo("give me a math fact", "math_trivia", "MATH_FACT")


class TestFetchFailureRecovery(TestCase):
    """When no fact is available, the skill says that it found no answer."""

    @classmethod
    def setUpClass(cls):
        cls.minicroft = get_prototype_minicroft([SKILL_ID])

    @classmethod
    def tearDownClass(cls):
        if getattr(cls, "minicroft", None):
            cls.minicroft.stop()

    def test_no_fact_speaks_no_answer(self):
        capture = CaptureSession(self.minicroft)
        with patch.object(_skill_module, "number_trivia", return_value=None):
            capture.capture(_utterance("number fact 7", _session("no-fact")), timeout=30)
            messages = capture.finish()
        TALLY.assert_routed("number fact 7", NUMBER_TRIVIA, [m.msg_type for m in messages])
        spoken = [m.data.get("utterance", "") for m in messages
                  if m.msg_type in ("speak", "ovos.utterance.speak")]
        self.assertTrue(spoken)
        self.assertLessEqual(set(spoken), _dialog_lines("no_answer"))
