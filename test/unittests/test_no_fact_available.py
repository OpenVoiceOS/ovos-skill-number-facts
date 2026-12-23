"""The user hears an answer when the skill has no fact, and never waits without a limit."""
from unittest import mock
from urllib.error import URLError

import ovos_skill_number_facts as skill_module
import pytest
from ovos_bus_client.message import Message
from ovos_utils.fakebus import FakeBus

HANDLERS = ["handle_numbers", "handle_math"]


@pytest.fixture
def skill():
    skill = skill_module.NumbersSkill()
    skill._startup(FakeBus(), "ovos-skill-number-facts.openvoiceos")
    yield skill
    skill.default_shutdown()


@pytest.mark.xfail(strict=True, raises=URLError, reason="ovos-skill-number-facts#153")
@pytest.mark.parametrize("handler", HANDLERS)
@pytest.mark.parametrize("data", [
    {"utterance": "tell me a fact about the number 7", "number": "7"},
    {"utterance": "tell me a fact about numbers"},
    {"utterance": "tell me a random fact about numbers", "random": "random"},
])
def test_no_answer_is_the_only_line_when_the_service_is_gone(skill, handler, data):
    with mock.patch.object(skill_module, "urlopen", side_effect=URLError("timed out")), \
            mock.patch.object(skill, "speak") as speak, \
            mock.patch.object(skill, "speak_dialog") as speak_dialog:
        getattr(skill, handler)(Message("test", data))
    speak.assert_not_called()
    speak_dialog.assert_called_once_with("no_answer")


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="ovos-skill-number-facts#153")
@pytest.mark.parametrize("handler", HANDLERS)
@pytest.mark.parametrize("number", ["7", None])
def test_each_request_has_a_timeout(skill, handler, number):
    data = {"utterance": f"fact about number {number}"}
    with mock.patch.object(skill_module, "urlopen") as urlopen, \
            mock.patch.object(skill, "speak"), mock.patch.object(skill, "speak_dialog"):
        getattr(skill, handler)(Message("test", data))
    assert urlopen.call_args.kwargs.get("timeout")


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="ovos-skill-number-facts#154")
@pytest.mark.parametrize("handler", HANDLERS)
@pytest.mark.parametrize("number", ["1.5", "3.14", "one half"])
def test_a_number_that_is_not_whole_gets_no_fact_about_another_number(skill, handler, number):
    data = {"utterance": f"tell me a fact about the number {number}", "number": number}
    with mock.patch.object(skill_module, "urlopen") as urlopen, \
            mock.patch.object(skill, "speak") as speak, \
            mock.patch.object(skill, "speak_dialog") as speak_dialog:
        getattr(skill, handler)(Message("test", data))
    urlopen.assert_not_called()
    speak.assert_not_called()
    speak_dialog.assert_called_once_with("no_answer")


@pytest.mark.xfail(strict=True, raises=AssertionError, reason="ovos-skill-number-facts#154")
def test_the_first_number_of_the_slot_wins(skill):
    """"second" is also a unit of time, so numtag gives it less confidence than "third"."""
    data = {"utterance": "tell me a fact about the number second or third",
            "number": "second or third"}
    with mock.patch.object(skill_module, "number_trivia", return_value="FACT") as fact, \
            mock.patch.object(skill, "speak"):
        skill.handle_numbers(Message("test", data))
    fact.assert_called_once_with(2)


@pytest.mark.parametrize("lang, utterance, slot, number", [
    ("en-US", "tell me a fact about the number seven", "seven", 7),
    # the slot alone reads as the article, the full sentence as the number
    ("pt-PT", "diz-me uma curiosidade sobre o número um", "um", 1),
])
def test_a_number_in_the_slot_is_read(skill, lang, utterance, slot, number):
    with mock.patch.object(type(skill), "lang", lang), \
            mock.patch.object(skill_module, "number_trivia", return_value="FACT") as fact, \
            mock.patch.object(skill, "speak"):
        skill.handle_numbers(Message("test", {"utterance": utterance, "number": slot}))
    fact.assert_called_once_with(number)
