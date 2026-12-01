NLP - Experiential Learning Project - Phase-1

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
