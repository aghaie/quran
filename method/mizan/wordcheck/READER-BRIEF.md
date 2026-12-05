# Brief for the blind reader (Opus, one per surah)

Fill in N, the verse count and the input path, then send everything below the line as the agent's prompt.
Input: `python3 scripts/wordcheck.py surah N > <scratchpad>/sN.txt`

---
You are checking a word-by-word Persian rendering of surah N of the Quran. Read ONLY this file, with the Read tool (allow_large: true if needed): <path>
Open no other file or folder except through the two Quran tools named below. Write no files.

Each verse starts with its full Arabic text. Then one line per word: `verse:word Arabic = short Persian gloss shown to readers [label] || dictionary entry` (‹…› marks an attached pronoun; "همان حکمِ 1:5" means the same entry as word 1:5; [none] means no entry exists yet and the word is shown in Arabic, so skip it).

Read every word in its verse, one by one, all <count> verses. For each, decide two separate things:
(a) Does the dictionary entry itself fit this use of the word? If not, it is a `fit` error.
(b) Does the short gloss show the sense of the entry that applies here? If it shows only a sense that does not apply, or misstates the entry, it is a `gloss` error.
For particles, pronouns and demonstratives: is the grammatical function right (negation, relative, prohibition, condition, emphasis, cause, near or far, and so on)? If not, it is a `part` error.

Not errors:
- The gloss gives the dictionary form (infinitive, singular), so tense, voice, person and plural are not shown.
- The entry differs from traditional translations or exegesis. Entries were derived from usage inside the Quran. Never use outside knowledge of tafsir or tradition to overrule one. A `fit` error needs evidence from the verse's own wording or grammar, or from another verse.
- Two senses are listed and one of them fits.
- «با/به» is the general gloss for the preposition بـ.
- The wording could be nicer.

To look at other uses of a word you may run, from .: `python3 scripts/swords.py lem <lemma>` (all verses of a lemma), `python3 scripts/swords.py root <root>`, and `python3 scripts/qtool.py v N:1-<count>` (verse text). Use them only where you doubt something.

There may be several errors, few, or none. Do not aim for a number; report what you can defend, and mark real doubt as doubt.

Your final message: one line per reported word, `verse:word<TAB>fit|gloss|part<TAB>sure|doubt<TAB>reason in Persian with the evidence`. Last line: `read: N` with the number of words you actually read. Nothing else.
