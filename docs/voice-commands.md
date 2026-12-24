# Voice commands

<!-- agent-hint
covers: intents, number reading, spoken answers, failures and languages
source: __init__.py, locale/
generated: no
verify: python3 docs/check_examples.py
see: README.md, docs/index.md
-->

This page tells you what the skill matches, which number it uses and what it speaks.

## Intents

Each intent is a file of sentence templates in `locale/<lang>/`.

| Intent | Example | Request with a number | Request with no number |
| :--- | :--- | :--- | :--- |
| `number_trivia.intent` | "tell me a fact about the number 7" | `http://numbersapi.com/<n>/trivia` | `http://numbersapi.com/random/trivia` |
| `math_trivia.intent` | "tell me a math fact" | `http://numbersapi.com/<n>/math` | `http://numbersapi.com/random/math` |

## How the skill reads the number

The skill gives your full sentence to [numtag](https://github.com/TigreGotico/numtag), in the language of the request. It does not read the `{number}` slot of the template.

- You can say digits or number words. In "number fact a dozen", the number is 12.
- An article is not a number. The Portuguese "uma curiosidade" holds no number.
- When the sentence holds two numbers, the skill takes the one that `numtag` reads with the highest confidence. When the confidence is equal, it takes the first number.
- The skill cuts a fraction to a whole number, so 3.14 becomes 3. See [issue #154](https://github.com/OpenVoiceOS/ovos-skill-number-facts/issues/154).

## What the skill speaks

The skill speaks the text from the service as it is. It sends no language to the service and it does not translate the answer.

A number-fact request with no number gets two answers. First, the skill speaks a line of `no_number_found.dialog` in your language. Then it speaks a random trivia fact. This also occurs when you ask for a random fact. See [issue #156](https://github.com/OpenVoiceOS/ovos-skill-number-facts/issues/156).

A math-fact request with no number gets only a random math fact.

## When the service does not answer

The skill sets no timeout on the request and has no other source of facts. When the request fails, the handler raises an exception. `ovos-workshop` then speaks its general error line, and the user hears no fact. See [issue #153](https://github.com/OpenVoiceOS/ovos-skill-number-facts/issues/153).

## Languages

Each sentence comes from a template in the locale file, with 7 in the `{number}` slot.

| Language | Number fact | Math fact |
| :--- | :--- | :--- |
| pt-PT | "diz-me um facto sobre o número 7" | "diz-me uma curiosidade matemática" |
| pt-BR | "me diga um fato sobre o número 7" | "me diga um fato matemático" |
| es-CO | "dime una curiosidad sobre el número 7" | "dime una curiosidad matemática" |
| fr-FR | "donne-moi un fait sur le nombre 7" | "donne-moi une anecdote de maths" |
| it-IT | "dimmi una curiosità sul numero 7" | "dimmi un fatto di matematica" |
| de-DE | "nenne mir eine Tatsache über die Zahl 7" | "nenne mir eine mathematische Tatsache" |
| nl-NL | "weetje over het getal 7" | "geef me een wiskunde weetje" |
| da-DK | "fortæl mig et faktum om tallet 7" | "fortæl mig et faktum om matematik" |
| kab | "efk-iyi-d taqsiṭ ɣef umḍan 7" | "ini-yi-d tadyant n tusnakt" |
| hi-IN | not supported | not supported |
| bn-IN | not supported | not supported |
| mwr | not supported | not supported |
| ca-ES | "digues-me una curiositat sobre el número 7" | "digues-me una curiositat matemàtica" |
| en-US | "tell me a fact about the number 7" | "tell me a math fact" |
| es-ES | "dime un hecho sobre el número 7" | "dime un hecho matemático" |
| eu-ES | "kontatu 7 zenbakiari buruzko gertakari bat" | "esan matematika gertakari bat" |
| fa-IR | "حقایق عدد 7" | "حقایق ریاضی" |
| gl-ES | "dime unha curiosidade sobre o número 7" | "dime unha curiosidade matemática" |
| oc-FR | "digas-me una curiositat sul numèro 7" | "digas-me una curiositat matematica" |
| pl-PL | "fakt o liczbie 7" | "fakt matematyczny" |
| ru-RU | "Факт о числе 7" | "Математический факт" |
| sv-SE | "ge mig fakta om numret 7" | "ge mig ett matte fakta" |

The math-fact templates have a `{number}` slot in these languages only: en-US, da-DK, kab.

This command prints the set of locales:

```bash
ls locale
```

---
[Home](index.md)
