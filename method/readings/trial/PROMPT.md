Project .. Produce the reading of ONE surah: {N}. Output is in Persian. Write to method/readings/trial/{MODEL}/{N}.md (NOT the main readings folder).

Read first, in this order:
1. method/readings/BRIEF.md: the full contract, including every closing section.
2. method/readings/TECHNIQUES.md: 20 finding-techniques. Apply each to this surah.
3. method/readings/candidates/{N}.md: machine-generated candidates. Start from these: for each one, read the ayahs and decide whether the link is meaningful or accidental.
4. method/readings/packets/{N}.md: text, rare roots, network links, the teacher's readings, verdicts, 8 tafsirs.
Model of style: method/readings/112.md.

Rules:
- Write the file EARLY (after the first pass), then refine. A dropped connection must not lose the work.
- Every count claim («فقط N بار») states its unit (root / lemma / exact form) and lists all N places, verified with grep on method/fix/quran.txt or ROOT:/LEM: in method/fix/morphology.txt.
- Novelty: run `python3 scripts/novelty.py a b c d ...` with all pairs in one final call, AND read the Ibn Ashur and Biqa'i text. "New" only if the claim itself is absent. Use «بخشی» per BRIEF.
- Before any رد of a teacher reading, read his original words in youtube/merged/<id>.txt (use python; some filenames start with "-").
- «…» is ONLY for verbatim Quran quotes; ‹…› is for tafsir/Lane/teacher quotes; Persian words in bold.
- `python3 scripts/vcheck.py <your file>` must give 0 errors.
- End with «داوری‌های واژگانی برای میزان» and «درسِ روش». In «درسِ روش» state explicitly: (a) which TECHNIQUES numbers produced findings; (b) which of your findings were NOT in candidates/{N}.md.

Do NOT read anything under method/readings/trial/ except your own output file. Do NOT edit PROGRESS.md, README.md, mizan.md or verdicts.jsonl. Do NOT commit.
Final message (≤7 lines, Persian): the 1–2 strongest findings with novelty status; which were not in the candidates list.
