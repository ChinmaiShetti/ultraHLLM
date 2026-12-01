"""Analyze the pinned Kannada sample. Run with Python 3.12, regex and matplotlib."""
from collections import Counter
from itertools import accumulate
from bisect import bisect_left
from pathlib import Path
import csv
import json
import unicodedata

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import regex as re

ROOT = Path(__file__).resolve().parent
WORD = re.compile(r"(?V1)[\p{Kannada}&&\p{L}][\p{Kannada}&&[\p{L}\p{M}]]*")
GRAPHEME = re.compile(r"\X")
BOUNDARY = re.compile(r"""[.!?।॥]+[”’"')\]]*|(?<=\s)\|(?=\s|$)""")
ABBREVIATIONS = set("ಡಾ ಶ್ರೀ ಪ್ರೊ ಸಂ ಕಿ ಮೀ ಕ್ರಿ ಶ ಪೂ ಇ ದಿ ನಂ ರೂ ಸೆಂ ಮಿ ಗ್ರಾಂ".split())
STOP = set("ಉಲ್ಲೇಖಗಳು|ಆಕರಗಳು|ಬಾಹ್ಯ ಕೊಂಡಿಗಳು|ಹೊರಗಿನ ಕೊಂಡಿಗಳು|ಪರಾಮರ್ಶನ|ಆಕರ ಗ್ರಂಥಗಳು|ಆಧಾರಗಳು|ಬಾಹ್ಯ ಸಂಪರ್ಕಗಳು".split("|"))


def sentences(line):
    start = 0
    for end in BOUNDARY.finditer(line):
        pos = end.start()
        if end.group() == ".":
            before = line[:pos]
            after = line[end.end():]
            if before[-1:].isdigit() and after[:1].isdigit():
                continue
            last = re.search(r"[\p{L}\p{M}]+$", before)
            if after.strip() and last and (last[0] in ABBREVIATIONS or len(GRAPHEME.findall(last[0])) == 1):
                continue
            if before[-1:].isdigit() and after[:1].isspace() and before[start:].strip().isdigit():
                continue
        part = line[start:end.end()].strip()
        if WORD.search(part):
            yield part
        start = end.end()
    part = line[start:].strip()
    if WORD.search(part):
        yield part


def table(name, columns, rows):
    with (ROOT / name).open("w", encoding="utf8", newline="") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(columns)
        writer.writerows(rows)


def save_lines(name, lines):
    (ROOT / name).write_text("\n".join(lines) + "\n", encoding="utf8", newline="\n")


def distribution(name, counts, xlabel):
    ordered = sorted(counts.items())
    table(name + ".csv", ["length", "frequency"], ordered)
    fig, ax = plt.subplots(figsize=(8, 4.4))
    ax.bar(*zip(*ordered), color="#216b76", width=0.85)
    ax.set(xlabel=xlabel, ylabel="Frequency (log scale)", yscale="log",
           title=xlabel + " in Kannada Wikipedia prose")
    fig.tight_layout()
    fig.savefig(ROOT / (name + ".png"), dpi=160)
    plt.close(fig)


raw, clean, lengths, audit = Counter(), Counter(), Counter(), Counter()
paragraphs, lines, sources, seen = [], [], [], set()
for item in map(json.loads, (ROOT / "articles.jsonl").read_text("utf8").splitlines()):
    raw.update(item["text"].split())
    first = len(lines)
    for original in item["text"].splitlines():
        para = unicodedata.normalize("NFC", original).replace("\u200c", "").replace("\u200d", "")
        para = re.sub(r"https?://\S+|<[^<>\n]{1,120}>|\[[0-9೦-೯, –-]+\]", " ", para)
        para = " ".join(para.split())
        if para.strip(" :") in STOP:
            break
        if len(WORD.findall(para)) < 3 or not re.search(r'[.!?।॥]["”’\')\]]*$', para):
            continue
        if para in seen:
            audit["duplicate_paragraphs"] += 1
            continue
        seen.add(para)
        parts = list(sentences(para))
        assert WORD.findall(para) == [w for s in parts for w in WORD.findall(s)]
        paragraphs.append(para)
        lines.extend(parts)
    sources.append((item["id"], item["title"], item["url"], len(lines)-first, first+1 if len(lines)>first else ""))
for line in lines:
    words = WORD.findall(line)
    lengths[len(words)] += 1
    clean.update(words)
save_lines("corpus.txt", paragraphs)
save_lines("sentences.txt", lines)
table("sources.csv", ["article_id","title","url","sentences","first_sentence_line"], sources)
coverage = []
for label, freq in [("initial", raw), ("clean", clean)]:
    ranked = sorted(freq.items(), key=lambda pair: (-pair[1], pair[0]))
    table(label + "_frequency.csv", ["form","count"], ranked)
    cumulative = list(accumulate(n for _, n in ranked))
    for pct in (10, 25, 50, 90, 95):
        i = bisect_left(cumulative, (freq.total()*pct+99)//100)
        coverage.append((label,pct,i+1,cumulative[i]))
table("coverage.csv", ["stage","target_percent","minimum_types","covered_tokens"], coverage)
word_lengths = Counter()
for word, count in clean.items():
    word_lengths[len(GRAPHEME.findall(word))] += count
distribution("sentence_lengths", lengths, "Sentence length (Kannada word tokens)")
distribution("word_lengths", word_lengths, "Word length (extended grapheme clusters)")
assert sum(k*v for k,v in lengths.items()) == clean.total() == word_lengths.total()
assert lengths.total() == len(lines) == sum(s[3] for s in sources)
print("articles, retained, paragraphs, sentences", len(sources),sum(s[3]>0 for s in sources),len(paragraphs),len(lines))
print("initial, clean, singleton",raw.total(),len(raw),clean.total(),len(clean),sum(n==1 for n in clean.values()))
print(coverage, audit)
print("common",clean.most_common(8),"raw",raw.most_common(10))
for d in (lengths,word_lengths):
    cum = list(accumulate(d[k] for k in sorted(d)))
    print("mean median mode max",sum(k*v for k,v in d.items())/d.total(),sorted(d)[bisect_left(cum,(d.total()+1)//2)],d.most_common(1),max(d))
