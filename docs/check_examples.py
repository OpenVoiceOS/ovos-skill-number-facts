#!/usr/bin/env python3
"""Compare the documentation with the code and the locale files.

Standard library only. Prints what it compared. Exits 1 on a difference.
"""
import ast
import re
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALE = ROOT / "locale"
PAGES = ["README.md", "docs/index.md", "docs/voice-commands.md"]
INTENTS = ["number_trivia.intent", "math_trivia.intent"]
UNSUPPORTED = ["hi-IN", "bn-IN", "mwr"]
LEADERS = ["pt-PT", "pt-BR", "es-CO", "fr-FR", "it-IT", "de-DE", "nl-NL", "da-DK", "kab",
           *UNSUPPORTED]

errors = []


def check(ok, message):
    if not ok:
        errors.append(message)


def read(path):
    return (ROOT / path).read_text(encoding="utf-8")


def lines(path):
    return [line.strip() for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def expand(template):
    """Every sentence that a template writes: [optional] and (one|of)."""
    group = re.search(r"\[([^\[\]()]*)\]|\(([^\[\]()]*)\)", template)
    if not group:
        yield " ".join(template.split())
        return
    optional, choice = group.groups()
    options = ["", *optional.split("|")] if optional is not None else choice.split("|")
    for option in options:
        yield from expand(template[:group.start()] + option + template[group.end():])


def sentences(lang, intent):
    return {s for t in lines(LOCALE / lang / intent) for s in expand(t)}


def matches(utterance, lang, intent):
    known = sentences(lang, intent)
    return utterance in known or re.sub(r"\d+", "{number}", utterance) in known


def rows(page, header):
    """Cells of the table whose first header cell is `header`."""
    table = []
    inside = False
    for line in read(page).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells[0] == header:
            inside = True
        elif inside and line.startswith("|"):
            if not set(cells[0]) <= set(":- "):
                table.append(cells)
        elif inside:
            break
    check(table, f"{page}: no table with the header {header!r}")
    return table


def quoted(text):
    return re.findall(r'"([^"]+)"', text)


locales = sorted(p.name for p in LOCALE.iterdir() if p.is_dir())

# URLs of the fetch functions
source = read("__init__.py")
urls = {node.value.replace("%d", "<n>") for node in ast.walk(ast.parse(source))
        if isinstance(node, ast.Constant) and str(node.value).startswith("http://numbersapi.com/")}
table_urls = set()
for name, example, with_number, without in rows("docs/voice-commands.md", "Intent"):
    intent = name.strip("`")
    check(intent in INTENTS and intent in source, f"unknown intent {intent}")
    kind = "trivia" if intent == INTENTS[0] else "math"
    check(with_number.strip("`") == f"http://numbersapi.com/<n>/{kind}", f"{intent}: URL with a number")
    check(without.strip("`") == f"http://numbersapi.com/random/{kind}", f"{intent}: URL with no number")
    table_urls |= {with_number.strip("`"), without.strip("`")}
    check(matches(quoted(example)[0], "en-US", intent), f"{intent}: example {example} matches no template")
check(urls == table_urls, f"URLs differ: code {sorted(urls)}, page {sorted(table_urls)}")
print(f"compared {len(urls)} URLs with __init__.py")

# README sentences and the dialog lines they quote
dialog = lines(LOCALE / "en-US" / "no_number_found.dialog")
results = {"A trivia fact about 666": INTENTS[0], "A math fact about 5": INTENTS[1],
           "A math fact about a random number": INTENTS[1],
           "A trivia fact about a random number": INTENTS[0]}
said = rows("README.md", "You say")
for utterance, result, answer in said:
    intent = results.get(result)
    check(intent, f"README: unknown result {result!r}")
    utterance = quoted(utterance)[0]
    check(intent and matches(utterance, "en-US", intent), f"README: {utterance!r} is not in {intent}")
    number = re.search(r"\d+", utterance)
    stated = re.search(r"\d+", result)
    check((number and number[0]) == (stated and stated[0]), f"README: wrong number for {utterance!r}")
    if quoted(answer):
        check(quoted(answer) == dialog, "README: quoted dialog lines differ from the .dialog file")
print(f"compared {len(said)} README sentences and {len(dialog)} dialog lines")

other = re.findall(r'"([^"]+)" \((\w+-\w+)\)', read("README.md"))
for utterance, lang in other:
    check(matches(utterance, lang, INTENTS[0]), f"README: {utterance!r} is not in {lang}")
check(len(other) == 3, "README: expected 3 sentences in other languages")
print(f"compared {len(other)} sentences in other languages")

# docs/index.md: the example sentence and the intent names
index = read("docs/index.md")
examples = quoted(index)
check(examples, "docs/index.md: no example sentence")
for utterance in examples:
    check(matches(utterance, "en-US", INTENTS[0]), f"docs/index.md: {utterance!r} is not in {INTENTS[0]}")
check(set(re.findall(r"`(\w+\.intent)`", index)) == set(INTENTS), "docs/index.md: intent names differ")
print("compared the example and the intent names of docs/index.md")

# language table
table = rows("docs/voice-commands.md", "Language")
listed = [row[0] for row in table]
expected = LEADERS + [lang for lang in locales if lang not in LEADERS]
check(listed == expected, f"language rows differ: expected {expected}, page {listed}")
for lang, *cells in table:
    if lang not in locales:
        check(cells == ["not supported"] * 2, f"{lang}: has no locale but is not marked")
        continue
    for cell, intent in zip(cells, INTENTS):
        check(quoted(cell) and matches(quoted(cell)[0], lang, intent), f"{lang} {intent}: {cell}")
print(f"compared {len(table)} language rows with {len(locales)} locales")

# math templates that take a number
slot = {lang for lang in locales if "{number}" in (LOCALE / lang / INTENTS[1]).read_text(encoding="utf-8")}
claim = re.search(r"slot in these languages only: (.+)\.$", read("docs/voice-commands.md"), re.M)
stated = set(claim[1].split(", ")) if claim else set()
check(stated == slot, f"math number slot: code {sorted(slot)}, page {sorted(stated)}")
print(f"compared {len(slot)} locales with a number slot for math")

# skill id
project = tomllib.loads(read("pyproject.toml"))["project"]
skill_id = next(iter(project["entry-points"]["opm.skill"]))
for page in ("README.md", "AGENTS.md"):
    check(f"`{skill_id}`" in read(page), f"{page}: skill id {skill_id} missing")
print(f"compared the skill id {skill_id}")

# relative links
checked = 0
for page in PAGES:
    for target in re.findall(r"\]\(([^)\s]+)\)", read(page)):
        if "://" in target:
            continue
        checked += 1
        file, _, anchor = target.partition("#")
        path = (ROOT / page).parent / file
        check(path.exists(), f"{page}: broken link {target}")
        if anchor and path.exists():
            heads = [re.sub(r"[^\w\- ]", "", h.lower()).replace(" ", "-")
                     for h in re.findall(r"^#+ (.+)$", path.read_text(encoding="utf-8"), re.M)]
            check(anchor in heads, f"{page}: broken anchor {target}")
print(f"compared {checked} relative links")

for error in errors:
    print(f"FAIL {error}")
print(f"differences: {len(errors)}")
sys.exit(1 if errors else 0)
