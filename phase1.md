# Phase 1 walkthrough · Building and analyzing a Kannada text corpus

We started with 1,600 Kannada Wikipedia articles and produced 17,927 cleaned paragraphs and 66,008 sentences. We then used the same text to answer three questions. Which written words occur most often? How many different words account for a given share of the text? How long are the words and sentences? The [results report](analysis/report.md) includes the graphs. The notes below follow the work from source selection to verification.

## 1. Choose the language and source

Our first choice was Havyaka Kannada. When we tried to retrieve article text from Havyaka Vishwa and Oppanna, both sites returned HTTP 406. We used the agreed fallback, standard Kannada, and chose a dated Kannada Wikipedia snapshot so that we could identify exactly which collection we analyzed. The results describe written encyclopedia prose. A study of spoken or Havyaka Kannada would need samples from those varieties.

## 2. Download a reproducible sample

We used Python 3.12 and the `requests` library to query the Hugging Face dataset server for the `20231101.kn` configuration of `wikimedia/wikipedia`. The snapshot contained 31,437 articles. We took rows 0–99, then 2,000–2,099, continuing at the same interval through 30,000–30,099. These 16 batches gave us 1,600 articles spread across the snapshot. This sampling rule is repeatable, although neighboring rows can cover related topics.

The script checked that each response contained 100 records, that the server reported no truncated fields, and that all article IDs were unique. It saved one JSON object per line, including the article ID, title, URL, and text. Keeping these records lets us rerun the analysis offline or trace a surprising result back to its source. [Collection script](analysis/collect.py) · [Original article records](analysis/articles.jsonl)

## 3. Count the text before cleaning

A **token** is one occurrence of a word under a chosen counting rule. A **type** is a distinct form under that rule. For example, in `ಈ ಮನೆ ಈ ಊರು`, there are four tokens and three types because `ಈ` occurs twice.

For the baseline we applied Python’s `str.split()` to each original article body and counted the resulting whitespace-separated fields with `collections.Counter`. We obtained **947,596 tokens and 247,870 types**. This simple rule revealed a problem we could measure. A standalone hyphen appeared 2,634 times, and a word followed by a comma could be counted separately from the same word without the comma. The baseline gave us something concrete to compare against after cleaning. [Initial frequency table](analysis/initial_frequency.csv)

## 4. Clean the paragraphs and export plain text

The snapshot already supplied article bodies as text, so we could process them directly. The analysis script applied these rules in order to each source line:

1. Normalize Unicode to NFC with Python’s `unicodedata.normalize`, remove zero-width joiners and non-joiners, and collapse repeated whitespace. This makes equivalent Unicode representations and spacing more consistent for comparison.
2. Use the `regex` package to strip URLs, short tag-like fragments, and bracketed numeric citations. Stop reading an article at a recognized reference or external-links heading, such as `ಉಲ್ಲೇಖಗಳು`.
3. Keep a line as prose if it contains at least three Kannada word forms and ends in recognized sentence punctuation, optionally followed by a closing quote or bracket. This removes many headings and category labels. It also excludes some valid short or unpunctuated prose.
4. Compare each qualifying paragraph with a set of previously retained paragraphs. This removed **1,417 exact repeats** after normalization. Of the 1,600 articles, **1,532** contributed at least one retained sentence.

We wrote the retained paragraphs as UTF-8 with LF line endings. Python set both explicitly, so no separate encoding or line-ending conversion was needed. Libmagic identified the exports as UTF-8 Unicode text, and byte checks confirmed LF-only output. [Cleaned paragraph corpus](analysis/corpus.txt)

## 5. Count Kannada word forms and rank them

For the clean count, the tokenizer starts a word at a Kannada-script letter and includes the Kannada letters and combining marks that follow it. A comma ends a match, so `ಮತ್ತು` and `ಮತ್ತು,` contribute to the same form. Numbers, Latin letters, and punctuation can remain visible in the prose but do not count as Kannada words. A Kannada suffix attached to a number can still produce a word match.

We counted written forms as observed, including inflections, loanwords written in Kannada, and possible spelling errors. We sorted by descending count and used Unicode spelling to order ties. The result was **772,045 tokens and 164,668 types**. The reduction reflects both the prose filter and the new token rule. The most frequent form was `ಮತ್ತು` (“and”), with 17,952 occurrences. [Clean frequency table](analysis/clean_frequency.csv)

## 6. Calculate vocabulary coverage and interpret it

Coverage asks how many of the most frequent types we need to account for a chosen percentage of all token occurrences. We used `itertools.accumulate` to build running totals down each frequency table and `bisect_left` to find the first rank that reached each target.

| Target share of tokens | Types needed before cleaning | Types needed after cleaning |
|---|---:|---:|
| 10% | 34 | 22 |
| 25% | 469 | 308 |
| 50% | 5,136 | 3,249 |
| 90% | 153,111 | 87,464 |
| 95% | 200,491 | 126,066 |

For example, half of 772,045 is 386,022.5, so the 50% target requires at least 386,023 occurrences. The first 3,248 types cover 386,020. The next type contributes 30, bringing the total to 386,050. That is why the answer is exactly **3,249 types**.

The table also shows why rare forms matter. Moving from 90% to 95% takes another 38,602 types. Of all the forms we observed, 108,021 occur only once. A small vocabulary covers much of the running text, but it misses many individual spellings. [Coverage calculations](analysis/coverage.csv)

## 7. Split paragraphs into sentences

Within each retained paragraph, the script looks for full stops, question marks, exclamation marks, danda marks (`।` and `॥`), and a space-delimited vertical bar. A full stop requires another check before splitting. The coordinate `೧೩.೫೬` in sentence 1 contains a decimal point. The distance abbreviation `ಕಿ.ಮೀ.` in sentence 2 and the initials in `ಟಿ.ಪಿ.ಕೈಲಾಸ್` in sentence 301 also contain internal periods. These examples stayed together in the output.

We saved one sentence per line and recorded each article’s first sentence line and sentence count. The script checked that splitting every paragraph preserved its Kannada words in their original order. That check catches lost words. Accuracy of the individual boundaries was assessed by spot checks, so unfamiliar abbreviations or quotations may still cause errors. [Segmented sentences](analysis/sentences.txt) · [Article-to-sentence index](analysis/sources.csv)

## 8. Measure sentence and word lengths

For each sentence we counted its Kannada word tokens. For each word we counted **extended grapheme clusters** using the Unicode-aware pattern `\X`. This lets a letter and an attached vowel sign count together. For example, `ಮೀ` counts as one cluster. We weighted word lengths by frequency, so a form appearing 100 times contributes 100 observations.

| Measurement | Mean | Median | Most common | Maximum |
|---|---:|---:|---:|---:|
| Kannada words per sentence | 11.70 | 10 | 8 | 119 |
| Grapheme clusters per word occurrence | 4.45 | 4 | 3 | 21 |

We plotted the counts with Matplotlib. The horizontal axis gives the length and the vertical axis gives its frequency on a logarithmic scale, so rare lengths remain visible. Eight-word sentences occurred 5,187 times. The mean sentence length is higher than the median because longer sentences pull it upward. [Sentence-length graph](analysis/sentence_lengths.png) · [Word-length graph](analysis/word_lengths.png)

## 9. Verify the results and reproduce the analysis

The sentence counts in the article index add up to **66,008**. Adding the word counts of those sentences gives **772,045**, which also equals the total of the clean frequency table and the number of observations in the word-length distribution. For each coverage target, we checked both sides of the cutoff: the reported rank reached the target and the preceding rank fell short. The report records the findings, limitations, and source attribution. [Analysis script](analysis/analyze.py) · [Final report](analysis/report.md)

To reproduce the counts, CSV tables, and graphs from the saved articles, run these commands from the repository root with Python 3.12:

```powershell
python -m pip install regex==2024.9.11 matplotlib==3.10.8
python analysis/analyze.py
```

The second command runs offline and rewrites the derived outputs in `analysis/`. To repeat the download itself, install `requests` and run `python analysis/collect.py` before the analysis.

## Original assignment

1. Select a Language, preferably your mother tongue, or any other
Indian Language. Avoid English.

2. Form teams of four, based on chosen language. You will be
working throughout on the chosen language.

3. Collect a large text corpus for the selected language. If it
is not plain text, remove html/xml/other tags, remove headers if
any, extract/convert to plain text if it is in some other
format (such as Word Document, pdf, ...). Check with the 'file'
command on unix/linux, it should say "text". If encoding is
in UTF-16, convert it to UTF-8 using the 'iconv' command. If it has
cr-lf line terminators, use the 'dos2unix' command to convert it
to lf only. And so on.

4. Perform a Type-Token Analysis. The total number of Tokens you
got is known as the Size of the corpus. The total number of unique
word forms, called, Types, tells you how many different words you
have in the corpus. Count the frequency of occurrence of each Type.
Sort in decreasing order of frequency.

5. Perform a Coverage Analysis. This will tell you how many word
types are required to get a 10%, 25%, 50%, 90%, or 95% coverage
etc in the corpus.

6. Science involves Experimentation, Observation and Inference.
Avoid the tendency to do only the experiment part and leave the
observation and inference aspects to your teacher or boss! YOU
have to make critical observations YOURSELF, you will have to
draw meaningful and useful inferences YOURSELF. Go through the
output of your programs carefully. Record all the observations
carefully.

7. You may find, for example, that your initial analysis included
punctuation marks, special characters, words from other languages,
spelling errors, numbers and many other such things. Carefully
plan to deal with all such issues and repeat the above steps to get
better, cleaner data.

8. Segment paragraphs into Sentences. Note that the sentence
boundary marker (such as . or |) may also be used for other
purposes. Arrange sentences one per line.

9. Perform sentence length analysis and word length analysis, plot
graphs.

10. Prepare a detailed report of all the above steps.

Note: In the next phase, you will be continuing from here. You will
be developing word embeddings, building Language Models, training
Neural Networks, extracting Named Entities etc. Therefore, doing a
good job here is very important. The larger and cleaner the corpus
you build now, the better will be your results in the next phase.

Good Luck!
## Project language choice

Kannada is the selected language. Begin with Havyaka Kannada. The [Havyaka Vishwa column archive](https://havyakavishwa.com/category/ankana/) lists 18 installments in its Havyaka story series. Sample prose from this series and other authors, check that the article bodies are written in Havyaka, and count the usable words after cleaning. Preserve dialect spellings during cleanup.

If the available Havyaka material proves too small for the project, use standard Kannada throughout the corpus. [Kannada Wikipedia](https://kn.wikipedia.org/) is a fallback source.

## Completed analysis

The [Phase 1 report](analysis/report.md) documents the standard Kannada fallback, corpus, results, graphs, and verification.
