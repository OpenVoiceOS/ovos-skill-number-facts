# Numbers skill documentation

<!-- agent-hint
covers: the entry page and the reading order of the documentation
source: __init__.py, locale/
generated: no
verify: python3 docs/check_examples.py
see: README.md, docs/voice-commands.md
-->

Ask OpenVoiceOS for a trivia fact or a math fact about a number.

The skill has two intents: `number_trivia.intent` and `math_trivia.intent`.

The [README](../README.md) tells you how to install the skill. After the install, say "fact about number 666". The skill asks `http://numbersapi.com` for the fact and speaks the answer. [Issue #153](https://github.com/OpenVoiceOS/ovos-skill-number-facts/issues/153) reports that this service does not answer.

| Page | What you get there |
| :--- | :--- |
| [Voice commands](voice-commands.md) | The intents, how the skill reads the number, the spoken answers and the languages |
