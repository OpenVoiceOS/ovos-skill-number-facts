# Numbers

<!-- agent-hint
covers: what the skill does, how to install it, what to say, and its limits
source: __init__.py, pyproject.toml, locale/
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md, docs/voice-commands.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) skill speaks a trivia fact or a math fact about a number. It gets each fact from `http://numbersapi.com`.

[Issue #153](https://github.com/OpenVoiceOS/ovos-skill-number-facts/issues/153) reports that `numbersapi.com` does not answer. The skill has no other source of facts.

## Install

```bash
uv pip install --prerelease=allow ovos-skill-number-facts
```

The stable release 0.1.12 on PyPI requires `ovos-workshop` below 8.0.0. The code that these pages describe is in the prereleases.

Run the command in the environment that runs OpenVoiceOS, then restart OpenVoiceOS. The skill id is `ovos-skill-number-facts.openvoiceos`.

The skill needs an internet connection. It needs no API key.

## What to say

| You say | Result | It answers |
| :--- | :--- | :--- |
| "fact about number 666" | A trivia fact about 666 | The text from the service |
| "math fact about number 5" | A math fact about 5 | The text from the service |
| "random math fact" | A math fact about a random number | The text from the service |
| "tell me a fact about math" | A math fact about a random number | The text from the service |
| "random number trivia" | A trivia fact about a random number | "I couldn't find that number, here's a random one instead" or "I didn't catch which number you meant, so here's a random fact", then the text from the service |

The skill says one of these two lines for each number-fact request with no number. [Issue #156](https://github.com/OpenVoiceOS/ovos-skill-number-facts/issues/156) tracks this for requests that ask for a random fact.

In other languages you can say "diz-me um facto sobre o número 7" (pt-PT), "donne-moi un fait sur le nombre 7" (fr-FR) or "nenne mir eine Tatsache über die Zahl 7" (de-DE). The [voice commands page](docs/voice-commands.md#languages) lists a sentence for each language.

## Settings

The skill has no settings.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Voice commands](docs/voice-commands.md) | The intents, how the skill reads the number, and the languages |
| [OpenVoiceOS technical manual: fun and trivia skills](https://openvoiceos.github.io/beta-technical-manual/skill-examples-fun/) | This skill next to the other trivia skills |

## Related projects

- [ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop): the skill framework that the skill runs on.
- [numtag](https://github.com/TigreGotico/numtag): the library that reads the number in your request.

## Credits

[JarbasAI](https://github.com/JarbasAl)

## License

[Apache-2.0](LICENSE)
