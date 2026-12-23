# Numbers

An [OVOS](https://github.com/OpenVoiceOS) skill that reads trivia and math facts about numbers. It gets the facts from [numbersapi.com](http://numbersapi.com).

**That service does not respond, so the skill has no facts to read.** It answers each request with "I did not find an answer for that" or a similar line. [Issue #153](https://github.com/OpenVoiceOS/ovos-skill-number-facts/issues/153) tracks a new source of facts.

## Install

```bash
pip install ovos-skill-number-facts
```

## Usage

Say any of these phrases to the assistant. You hear a fact only when the service responds.

Random facts:

* "random math fact"
* "random number trivia"

Facts about a number you name:

* "fact about number 666"
* "math fact about number 5"

The skill finds the number in your request. If your request has no number, the skill asks numbersapi.com for a random fact.

The service has facts about whole numbers only. For a number such as 3.14, the skill says that it did not find an answer.

The skill says the same when the service gives no fact or does not respond in 5 seconds.

## Related projects

* [OpenVoiceOS/ovos-workshop](https://github.com/OpenVoiceOS/ovos-workshop): the skill framework this skill runs on
* [numtag](https://pypi.org/project/numtag/): finds the number in the request

## Credits

[JarbasAI](https://github.com/JarbasAl)

## License

[Apache-2.0](LICENSE)
