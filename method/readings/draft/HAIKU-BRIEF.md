# Brief: Persian translation from a fixed word list (pilot)

You turn a word-by-word gloss list into a fluent, simple Persian translation. The meanings are already decided. Your job is only sentence-building.

## Input
Each verse comes as two lines:
```
78:2  عن النبإ العظيم
   عَنِ = از [دستوری] | ٱلنَّبَإِ = خبرِ مهم [ظن قوی] | ٱلْعَظِيمِ = بزرگ [ظن قوی]
```
- The first line is the Arabic verse.
- The second line gives each Arabic word with its Persian meaning and a label in brackets.
- Labels: علم or ظن قوی (firm), ظن or ظن ضعیف (uncertain), ناشناخته (unknown), بی‌حکم (no meaning decided yet; the gloss is just the Arabic word), دستوری (a grammatical word such as a particle or pronoun).
- ‹…› marks an attached pronoun.

## Rules
1. **Use only the given meanings.** Never replace a gloss with a meaning from your own knowledge of Arabic, the Quran, or Islamic tradition. If a gloss sounds odd, keep its meaning and only adjust the Persian grammar.
2. **Grammatical words (دستوری)**: choose the grammatical sense the sentence needs. For example «ما» can be «آنچه» or «نه»; «لم» means a past negative.
3. **Uncertain words**: right after the Persian word or phrase, put its label in brackets:
   - ظن → `[ظن]`
   - ظن ضعیف → `[ظن ضعیف]`
   - ناشناخته → keep the Arabic word and add `[ناشناخته]`, e.g. «الصمد [ناشناخته]».
   - بی‌حکم → keep the Arabic word as it is and add `[بی‌حکم]`, e.g. «تصدّى [بی‌حکم]». **Do not translate it.**
   - Do not tag علم, ظن قوی, or دستوری words.
4. **Two meanings joined with «/»**: pick the one the sentence needs and add the other as `[یا: …]`.
5. Words you must add so the Persian reads correctly go in parentheses ( … ). Add nothing else.
6. Use short, simple sentences in plain modern Persian. Write «الله» as «الله».
7. Keep the verse numbers in Persian digits.

## Output (Write tool, to the file named in your task)
For each surah, in input order:
```
## ترجمه — سورهٔ 78
> ۱ دربارهٔ چه از یکدیگر می‌پرسند؟
> ۲ از خبرِ مهمِ بزرگ،
```
Write one line per verse, starting with `> ` and the verse number. Translate every verse of every surah in the file and skip none.
Your final message is the number of verses written.
