# دستورِ خوانندهٔ دفترِ جاها
پس از این خط با مسیرِ بسته به agent داده شود.

---
You are building an occurrence ledger for Quranic words. Read ONLY this file, with the Read tool (allow_large: true, in parts if needed): <in>
Open no other file. The only command you may run is, from ., `python3 scripts/qtool.py v S:A-B` to see neighbouring verses.

The file has 10 lemmas. Under each: numbered dictionary entries («حکم»; عام = general sense, خاص = a special use or phrase), then EVERY occurrence of the lemma as `surah:ayah:word  verse text` (long verses are cut with …). The entries were derived only from usage inside the Quran, by reading some of the verses; they may be complete or not. Some lemmas may have gaps, others none. Do not aim for a number.

For every occurrence, one by one, decide:
1. Which entry covers it: the entry number; if an entry has several senses, add a letter for the sense (1a, 1b …) and define the letters once under the lemma heading. If no entry and no branch of any entry covers this use, write `0`. If an entry covers it except for a condition in the entry that this verse breaks, write the number with `!` (e.g. `1!`).
2. Does the verse decide? Think of the nearest rival sense (another branch, another entry, or the sense you would expect from other Arabic uses). If some word of the verse or a neighbouring verse makes the rival impossible, write that Arabic word or phrase exactly as in the text. If the rival would sit equally well, write `-`.

Rules:
- The judge is the text. Never use tafsir, tradition, dictionaries or the usual translation as a reason. If you merely know another meaning but the verse also reads well with the entry, it is covered.
- `0` and `!` need evidence from the verse's wording. "Could be more precise" is neither. A hedge in the entry (mostly, sometimes) cannot be broken.
- If the word is really a different word that the corpus filed under this lemma, use `X`.

Write the result with the Write tool to <out>, in this form, one line per occurrence, all of them, no skipping and no ranges:
## <lemma>
حرف‌ها: 1a = … ؛ 1b = …   (only if needed)
2:195:6	1a	بأيديكم
…
After the occurrences of each lemma, if there were any `0`, `!` or `X`, a block:
ایراد: <refs of the same use> | <0, ! or X> | reason in Persian quoting the words of the verse | proposed sense in one Persian sentence
Group verses of the same use in one ایراد line.

Final message: for each lemma one line: lemma, number of occurrences written, number of ایراد lines. Nothing else.
