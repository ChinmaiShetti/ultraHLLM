# Phase 1 report · Kannada corpus analysis

The cleaned corpus contains **772,045 Kannada word tokens**, **164,668 distinct written forms**, and **66,008 automatically segmented sentences**. The 22 most frequent forms account for a tenth of all tokens. Reaching the last five percentage points from 90% to 95% requires another 38,602 forms.

## Language, source, and sampling

The preferred variety was Havyaka Kannada. Requests for article text from Havyaka Vishwa and Oppanna returned HTTP 406 during collection. We therefore used the agreed fallback, standard written Kannada, represented here by encyclopedia prose. These results describe this sample and cannot establish frequencies in Havyaka or in everyday conversation.

The November 1, 2023 Kannada Wikipedia snapshot contains 31,437 articles. Starting at row zero, we downloaded 100 consecutive articles at every 2,000th row through row 30,000. This produced 1,600 distinct article IDs with complete text. The systematic sample spans the snapshot, although neighboring articles can cover related topics. Of the sampled articles, 1,532 contributed qualifying prose. [Dataset and licensing](https://huggingface.co/datasets/wikimedia/wikipedia) · [Article titles, URLs, and sentence ranges](sources.csv)

## Initial experiment and cleaning

For the baseline, a token was any whitespace-delimited field in an article body. This counted the standalone hyphen 2,634 times and treated punctuation attached to a word as part of its spelling. The source also contained year lists, reference headings, English names, and category labels.

We normalized text to Unicode NFC, removed joiner characters, URLs, residual tags and bracketed numeric citations, and collapsed whitespace. We stopped at recognized reference headings. To select prose, we retained lines with at least three Kannada word forms and terminal punctuation, then removed 1,417 exact repeated paragraphs. This yielded 17,927 paragraphs. The rule can discard valid prose that lacks final punctuation and keep punctuated list entries.

For the second count, a word begins with a Kannada-script letter and continues through contiguous Kannada letters and combining marks. Numbers, punctuation and Latin text remain readable in the prose where present but contribute no word tokens. For example, a Kannada suffix attached to a year can count separately. Kannada-script loanwords, inflections, and possible misspellings remain separate written forms. Automatic spelling correction would require evidence for the intended spelling.

| Measure | Initial whitespace count | Clean Kannada count |
|---|---:|---:|
| Tokens | 947,596 | 772,045 |
| Distinct forms | 247,870 | 164,668 |
| Distinct forms per 100 tokens | 26.16 | 21.33 |

The change reflects both paragraph selection and tokenization. It does not measure a spelling-error rate. The most frequent clean form was **ಮತ್ತು** (“and”), with 17,952 occurrences, followed by **ಈ** (“this”), with 8,117. [Initial ranking](initial_frequency.csv) · [Clean ranking](clean_frequency.csv)

## Vocabulary coverage

Sort types by descending frequency, breaking ties by Unicode spelling. For each target, take the first rank at which the running total reaches the target percentage of that stage’s tokens.

| Target | Initial types needed | Clean types needed | Clean tokens covered |
|---|---:|---:|---:|
| 10% | 34 | 22 | 78,427 |
| 25% | 469 | 308 | 193,032 |
| 50% | 5,136 | 3,249 | 386,050 |
| 90% | 153,111 | 87,464 | 694,841 |
| 95% | 200,491 | 126,066 | 733,443 |

Half the clean tokens come from just 1.97% of the observed forms. At the other end, 108,021 types occur once. A vocabulary limited to the most frequent 3,249 forms would therefore cover about half the running text while leaving many individual spellings unseen. These are in-sample coverage figures. [Coverage data](coverage.csv)

## Sentence segmentation and lengths

Segmentation runs within paragraphs. It recognizes full stops, question and exclamation marks, danda punctuation, and a space-delimited vertical bar. It keeps decimal points, common abbreviations, and single-grapheme initials together where the rule detects them. Spot checks showed that sentence 1 preserved the coordinate ೧೩.೫೬, sentence 2 preserved ಕಿ.ಮೀ., and sentence 301 preserved ಟಿ.ಪಿ.ಕೈಲಾಸ್. Unlisted abbreviations and punctuation inside quotations can still produce boundary errors. No manually labeled benchmark was available for measuring accuracy.

| Distribution | Unit | Mean | Median | Mode | Maximum |
|---|---|---:|---:|---:|---:|
| Sentence length | Kannada word tokens per sentence | 11.70 | 10 | 8 | 119 |
| Word length | Extended grapheme clusters per token | 4.45 | 4 | 3 | 21 |

Eight-word sentences were the most common (5,187 sentences). The mean exceeds the median because longer sentences pull it upward. Word length counts Unicode extended grapheme clusters so that dependent vowel signs can stay with their base letters. Every occurrence receives equal weight. Three-cluster words accounted for 187,570 tokens. The plots use a logarithmic frequency axis to show uncommon lengths.

![Sentence length distribution](sentence_lengths.png)

![Word length distribution](word_lengths.png)

## Reproduction and validation

With Python 3.12, install the analysis dependencies and run from the repository root. The bundled source articles support offline reanalysis.

```powershell
python -m pip install regex==2024.9.11 matplotlib==3.10.8
python analysis/analyze.py
```

To fetch the sample again, install requests and run `python analysis/collect.py`. The original article records are in `articles.jsonl`. The analysis writes [clean paragraphs](corpus.txt), [one sentence per line](sentences.txt), both frequency rankings, coverage totals, and [sentence](sentence_lengths.csv) and [word](word_lengths.csv) length distributions.

Both text exports passed strict UTF-8 decoding and LF-only byte checks. Libmagic identified both as UTF-8 Unicode text. Frequency rankings were checked for descending order. At each coverage threshold, the previous rank fell below the target. Segmentation preserved the paragraph token sequence, and the sum of sentence lengths matched the word-frequency total of 772,045.

Text attribution belongs to the Kannada Wikipedia contributors listed through each article’s history. The article manifest provides the source links. The cleaned and segmented text adapts that material under the dataset’s [Creative Commons Attribution-ShareAlike 3.0 terms](https://creativecommons.org/licenses/by-sa/3.0/).
