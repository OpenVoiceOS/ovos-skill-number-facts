"""Facts without a network. Each kind has its own text, so a test can tell the handlers apart."""
from unittest import mock

import ovos_skill_number_facts as skill_module
import pytest


@pytest.fixture(autouse=True, scope="module")
def stub_facts():
    with mock.patch.multiple(
            skill_module,
            number_trivia=lambda n: "NUMBER_FACT", random_trivia=lambda: "NUMBER_FACT",
            number_math=lambda n: "MATH_FACT", random_math=lambda: "MATH_FACT"):
        yield
