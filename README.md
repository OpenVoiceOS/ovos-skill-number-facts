# Numbers

An [OVOS](https://github.com/OpenVoiceOS) skill that reads facts about numbers. It also covers math. It gets the facts from [numbersapi.com](http://numbersapi.com).

**That service does not respond, so the skill has no facts to read.** It answers each request with "I did not find an answer for that" or a similar line. [Issue #153](https://github.com/OpenVoiceOS/ovos-skill-number-facts/issues/153) tracks a new source of facts.

## Install

```bash
pip install ovos-skill-number-facts
```

## Usage

Say any of these phrases to the assistant.

Random facts:

* "random math fact"
* "random number trivia"

Facts about a number you name:

* "fact about number 666"
* "math fact about number 5"

The skill extracts the number from your request. If it finds none, it asks numbersapi.com for a random fact instead. The service has facts about whole numbers only.

When the service gives no fact, or does not reply in 5 seconds, the skill says that it did not find an answer.

## Related projects

* [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop): the skill framework this skill runs on
* [numtag](https://pypi.org/project/numtag/): finds the number in the request

## Credits

[JarbasAI](https://github.com/JarbasAl)

## License

[Apache-2.0](LICENSE)
