from fractions import Fraction
from urllib.request import urlopen

from numtag import Reason, tag_numbers
from ovos_utils.log import LOG
from ovos_workshop.decorators import intent_handler
from ovos_workshop.skills import OVOSSkill


# seconds to wait for numbersapi.com
TIMEOUT = 5


def extract_number(utterance: str, lang: str, slot: str = "") -> Fraction | None:
    """The number the user asks about, or None.

    The first number in the slot wins. An article there ("um") does not count:
    the full sentence tells whether it is a number ("o número um"). With no
    number in the slot, the highest confidence in the sentence wins, because
    "second" in "a second fact about a dozen" is not the number.
    """
    for mention in tag_numbers(slot, lang):
        if Reason.ARTICLE not in mention.reasons:
            return Fraction(mention.value)
    mentions = [m for m in tag_numbers(utterance, lang)
                if Reason.ARTICLE not in m.reasons]
    if not mentions:
        return None
    return Fraction(max(mentions, key=lambda m: m.confidence).value)


def fetch_fact(path: str) -> str | None:
    """The fact from numbersapi.com, or None when the service gives none."""
    try:
        with urlopen(f"http://numbersapi.com/{path}", timeout=TIMEOUT) as response:
            return response.read().decode("utf-8")
    except OSError as e:
        LOG.warning(f"numbersapi.com gave no fact for {path}: {e}")
        return None


def number_fact(n: Fraction, kind: str) -> str | None:
    """A fact about n. The service has facts about whole numbers only."""
    return fetch_fact(f"{n}/{kind}") if n.denominator == 1 else None


def number_trivia(n):
    return number_fact(n, "trivia")


def number_math(n):
    return number_fact(n, "math")


def random_trivia():
    return fetch_fact("random/trivia")


def random_math():
    return fetch_fact("random/math")


class NumbersSkill(OVOSSkill):

    def requested_number(self, message):
        if message.data.get("random"):
            return None
        return extract_number(message.data["utterance"], self.lang,
                              message.data.get("number") or "")

    def speak_fact(self, fact):
        if fact:
            self.speak(fact)
        else:
            self.speak_dialog("no_answer")

    @intent_handler("number_trivia.intent")
    def handle_numbers(self, message):
        number = self.requested_number(message)
        if number is not None and number is not False:
            self.speak_fact(number_trivia(number))
            return
        fact = random_trivia()
        # the dialog announces a random fact, so it needs one
        if fact and not message.data.get("random"):
            self.speak_dialog("no_number_found")
        self.speak_fact(fact)

    @intent_handler("math_trivia.intent")
    def handle_math(self, message):
        number = self.requested_number(message)
        if number is not None and number is not False:
            self.speak_fact(number_math(number))
        else:
            self.speak_fact(random_math())


if __name__ == "__main__":
    from ovos_utils.fakebus import FakeBus
    from ovos_bus_client.message import Message

    # print speak for debugging
    def spk(utt, *args, **kwargs):
        print(utt)


    s = NumbersSkill(skill_id="fake.test", bus=FakeBus())
    s.speak = spk

    s.handle_math(Message("", {"random": True}))
    s.handle_numbers(Message("", {"utterance": "fact about number six hundred sixty six"}))
