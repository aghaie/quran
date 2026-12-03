# refute-099 — adversarial review of 9 claims + 3 readings (surah 99, al-Zalzala)

Method: counts re-run on method/fix/quran.txt (diacritics stripped, normalised) and morphology.txt (QAC, Hafs). Tafsir text searched in all 8 files under method/ext/tafsir/ (diacritics stripped, so quotes below are undiacritised). Ibn Ashur (ar-tafseer-tahrir-al-tanwir, one record at 99:1 covering 1-8) and Biqa'i (nazam-al-durar, per-verse records 99:1-8) read in full. scripts/novelty.py run on all 20 pairs.
Note: novelty.py gives false positives (e.g. "99:7 -> 10:61" came from the 3-word probe "من مثقال ذرة" and from "وما تكون في" inside an unrelated sentence in Alusi); every hit below was read in context.

## Summary
| # | Verdict |
|---|---|
| 1 | NARROWED (count ok; "only 89:21 linked" is false; الإنسان link not specific to earth) |
| 2 | STANDS (count and pattern ok; weak-ish pattern, base rate ~18%) |
| 3 | NARROWED / partly NOT NEW (astonishment + 36:52 already in 3 tafsirs; only the 18:49 citation is new) |
| 4 | NOT NEW (scatter = by deeds is in Qurtubi/Ibn Abbas, Ibn Ashur, Biqa'i); also 53:40 has no شتى |
| 5 | NOT NEW (count ok; watering-place framing explicit in Ibn Ashur 99:6, Qurtubi, Razi, Alusi) |
| 6 | STANDS (count ok; caveat on "human conduct") |
| 7 | STANDS (caveat: 90:7 object is the person, tafsirs say the seer is God) |
| 8 | STANDS (Alusi "refers 99 to 10:61" is a novelty.py false positive; Qurtubi links 4:40 instead) |
| 9 | NARROWED (41:11 already in Ibn Ashur; 84:5 new; claim omits 41:12 which is the nearest أوحى parallel) |
| T1 | REFUTED by 22:1-2 and by the surah's own wording |
| T2 | REFUTED / unsupported |
| T3 | REFUTED by 10:61 |

## Claim 1 — «إذا + الأرض + passive» x4, then الإنسان
Count (a): grep `اذا (\S+ ){0,2}الارض` + passive check gives exactly 56:4 (اذا رجت الارض رجا), 84:3 (واذا الارض مدت), 89:21 (كلا اذا دكت الارض دكا دكا), 99:1 (اذا زلزلت الارض زلزالها). Other hits (3:156, 4:101, 9:118, 10:24, 32:10) are active verbs or other syntax, so the strict count is right.
Near-variant that breaks "exactly four" in spirit: 69:13-14 «فاذا نفخ في الصور نفخة واحدة / وحملت الارض والجبال فدكتا دكة واحدة» — إذا-clause, passive وحملت الأرض, and دُكّ (same verb as 89:21), one clause apart. Also 10:24 «حتى اذا اخذت الارض زخرفها» (active). So the form is four only if no intervening clause is allowed.
الإنسان pattern (a): 56 has no الإنسان at all (56:4 is the odd one out), so it is 3 of 4. And the pattern is NOT specific to الأرض: a scan of verses starting إذا/فإذا in surahs >= 50 with الإنسان within 8 verses gives also 75:7-10 (فاذا برق البصر ... 75:10 يقول الانسان يومئذ اين المفر), 79:34-35 (فاذا جاءت الطامة الكبرى / يوم يتذكر الانسان ما سعى), 82:1-6 (اذا السماء انفطرت ... 82:6 يا ايها الانسان). So "cosmic إذا -> الإنسان" is a wider sura-end pattern (82, 75, 79, 84, 89, 99); the earth-specific subset adds nothing beyond it.
Novelty (b): the claim "tafsirs only link 89:21 <-> 99:1" is FALSE.
- Ibn Ashur 89:21: «وذلك بما يحدثه الله فيها من زلازل كما في قوله: (اذا زلزلت الارض زلزالها) [الزلزلة: ١]» (links 89:21 to 99:1, as the claim says).
- Razi 89:21: «فاذا زلزلت الارض زلزلة بعد زلزلة ... وقال: وحملت الارض والجبال فدكتا دكة واحدة [الحاقة: ١٤] وقال: اذا رجت الارض رجا ... [الواقعة: ٤]» (links 89:21 to 56:4 and 69:14).
- Razi 99:1: «والمعنى: حركت حركة شديدة، كما قال: ﴿اذا رجت الارض رجا﴾ [الواقعة: ٤]» (99:1 <-> 56:4, for the meaning of the verb).
- Ibn Kathir 99:1: «وهذه كقوله تعالى: ﴿يا ايها الناس اتقوا ربكم ان زلزلة الساعة شيء عظيم﴾ [الحج: ١] وكقوله ﴿واذا الارض مدت والقت ما فيها وتخلت﴾ [الانشقاق: ٣، ٤]» (99:1 <-> 84:3-4).
- Ibn Ashur 84:5/84:2: «وتقدم الكلام على نظير ... كما قال تعالى: ﴿واخرجت الارض اثقالها﴾ [الزلزلة: ٢]» and Razi 84:4: «وهو كقوله: ﴿واخرجت الارض اثقالها﴾ [الزلزلة: ٢]» (84 <-> 99:2).
Not found in any tafsir: the الإنسان link (99:3 <-> 84:6 / 89:23) — novelty.py reports "نيامده" for both pairs. That sub-claim is new but is the part undermined by 75/79/82 above.
Also internal tension: all four verses (and 69:14) are Day-of-Judgment contexts (84:6 فملاقيه, 89:23 وجيء يومئذ بجهنم), which supports the Hour reading (see T1), not a replacement reading.
Verdict: NARROWED. Count correct; novelty of the verb-link claim REFUTED (three tafsirs link 99:1 to 56:4 / 84:3 / 89:21); الإنسان link is novel but not earth-specific.

## Claim 2 — passive «زُلزِل» x3, each followed by human speech
Count: morphology/quran grep for root زلزل gives 2:214 (وزلزلوا حتى يقول الرسول), 22:1 (noun زلزلة), 33:11 (وزلزلوا زلزالا شديدا), 99:1 (زلزلت, زلزالها). Passive verb exactly 3: 2:214, 33:11, 99:1. No active form. 33:12 «واذ يقول المنافقون» and 99:3 «وقال الانسان ما لها» follow. Holds.
Weakness: speech verbs (قال/يقول/قالوا/فيقول) occur in the same or next verse in 1135 of 6236 verses (about 18%), so "followed by speech" is a mild pattern (3/3 ~ 0.6% by naive base rate, but chosen after the fact; speakers differ: believers' messenger, hypocrites, "the human").
Novelty: novelty.py 99:1 vs 2:214 and 33:11 -> nothing. Searched 99:1-8 tafsirs for «وزلزلوا», «حتى يقول الرسول», «الاحزاب»: no hit. Ibn Ashur 99:1 only says «وتقدم الكلام على الزلزال في سورة الحج».
Verdict: STANDS (count and novelty). Rate it as a modest observation.

## Claim 3 — «ما لها» (99:3) echoes «مال هذا الكتاب» (18:49)
Exact-form check: «ما لها» as a question occurs only at 99:3; the string «ما لها» in 14:26, 38:15, 50:6 is "ما لها من ..." (statement). «مال هذا ...» occurs at 18:49 and 25:7 (مال هذا الرسول ياكل الطعام — worldly mockery, not reckoning). Other astonished «ما لـ» questions on the Day: 37:25 «ما لكم لا تناصرون», 38:62 «ما لنا لا نرى رجالا», 70:36 «فمال الذين كفروا قبلك مهطعين», 84:20 «فما لهم لا يؤمنون». So the idiom is generic; 18:49 is one of several.
Novelty: the astonishment itself is already stated.
- Biqa'i 99:3: «وقال الانسان ... على سبيل التعجب والدهش او الحيرة ويجوز ان يكون القائل الكافر كما يقول: ﴿من بعثنا من مرقدنا﴾ [يس: ٥٢]».
- Zamakhshari 99:3: «فيقولون ذلك لما يبهرهم من الامر الفظيع، كما يقولون: من بعثنا من مرقدنا».
- Razi 99:3: «قيل: هذا قول الكافر وهو كما يقولون: ﴿من بعثنا من مرقدنا﴾».
- Ibn Kathir 99:3: «اي: استنكر امرها ... وحينئذ استنكر الناس امرها».
- Ibn Ashur 99:3: «نزلت الارض منزلة قاصد مريد يتساءل الناس عن قصده».
Not found: any link 99:3 <-> 18:49 (novelty.py: none; grep «مال هذا الكتاب|يا ويلتنا|لا يغادر» in 99:1-8 tafsirs: none).
Verdict: NARROWED / partly NOT NEW. "Astonished question of the Day, cf. 36:52" is in three tafsirs; 36:52 is a closer parallel than 18:49 (18:49's object is the Book, and its speakers are the sinners reading it). Only the specific 18:49 citation is new and it is a weak echo (idiom shared with 25:7).

## Claim 4 — «أشتاتا» vs «جميعا» (24:61); «شتى» with سعي (92:4, 53:40)
Counts: «اشتات» occurs only at 24:61 and 99:6; «شتى» at 20:53 (نبات شتى), 59:14 (تحسبهم جميعا وقلوبهم شتى — this is a stronger جميعا/شتى pairing than the claim cites), 92:4 (ان سعيكم لشتى). 53:40 (وان سعيه سوف يرى) contains NO شتى: the claim's "شتى goes with سعي (92:4, 53:40)" is wrong for 53:40 (only a سعي/يرى link to 99:6 ليروا).
Novelty: "scattering = diverse deeds" is stated in the tafsirs of 99:6:
- Qurtubi 99:6: «وكان ابن عباس يقول: اشتاتا متفرقين على قدر اعمالهم اهل الايمان على حدة، واهل كل دين على حدة».
- Ibn Ashur 99:6: «والمراد: يصدرون متفرقين جماعات كل الى جهة بحسب اعمالهم وما عين لهم من منازلهم. واشير الى ان تفرقهم على حسب تناسب كل جماعة في اعمالها ... بقوله: ﴿ليروا اعمالهم﴾».
- Biqa'i 99:6: «اشتاتا اي متفرقين بحسب مراتبهم في الذوات والاحوال من مؤمن وكافر، وآمن وخائف، ومطيع وعاص».
Lexical side already in 24:61 tafsirs: Ibn Ashur 24:61 «الجميع: المجتمعون على امر. والاشتات: الموزعون فيما الشأن اجتماعهم فيه، قال تعالى: ﴿تحسبهم جميعا وقلوبهم شتى﴾ [الحشر: ١٤]»; Alusi 24:61 «ودل عليه هنا لمقابلته بقوله تعالى: ﴿او اشتاتا﴾»; Zamakhshari 92:4 «ان مساعيكم اشتات مختلفة». Only the explicit cross-link 99:6 <-> 24:61 / 92:4 is not stated (novelty.py: none).
Verdict: NOT NEW in substance (scatter = by deeds); the only residue is the 92:4 citation (the 53:40 part is an error).

## Claim 5 — «يصدر» Form I only at 99:6; ورد/صدر frames leaving a watering place
Count: morphology grep ROOT:صدر & POS=V gives 2 verbs only: 28:23 يُصْدِرَ (VF:4) and 99:6 يَصْدُرُ (VF:1). Count stands (Hafs). ورد verbs: 11:98 (IV), 21:99 (I), 28:23 (I) — 28:23 holds the ورد/صدر pair.
Novelty: the framing is already in four tafsirs of 99:6 (read directly).
- Ibn Ashur 99:6: «ومنه الصدر عن الماء بعد الورد، فاطلق هنا فعل (يصدر) على خروج الناس الى الحشر جماعات ... تشبيها بانصراف الناس عن الماء بعد الورد».
- Qurtubi 99:6: «فكانهم وردوا القبور فدفنوا فيها، ثم صدروا عنها. والوارد: الجائي. والصادر: المنصرف».
- Razi 99:6: «الصدور ضد الورود، فالوارد: الجائي، والصادر: المنصرف».
- Alusi 99:6: «وقال النقاش: الصدور مقابل الورود، فيردون المحشر ويصدرون منه متفرقين».
The only unstated piece is the explicit citation of 28:23.
Verdict: NOT NEW (count correct).

## Claim 6 — «أخبار» in exactly 9:94, 47:31, 99:4
Count: grep and morphology (ROOT:خبر, form أَخْبَار) give exactly 9:94 (قد نبانا الله من اخباركم وسيرى الله عملكم), 47:31 (ونبلو اخباركم), 99:4 (تحدث اخبارها). Stands. 9:94 does pair أخبار with «سيرى الله عملكم» (cf. 99:6 ليروا اعمالهم).
Caveats (fairness): (i) in 99:4 the possessive is the earth's, so "about human conduct" comes from the tradition, not the text (Tirmidhi hadith via Ibn Ashur/Qurtubi: «ان تشهد على كل عبد او امة بما عمل على ظهرها»); (ii) Tabari 99:4 records Ibn Mas'ud reading «يومئذ تنبئ اخبارها», which already touches the نبا/خبر pairing of 9:94 («قد نبانا»), though without citing it.
Novelty: novelty.py 99:4 vs 9:94, 47:31 -> none; no tafsir of 99:4 quotes either.
Verdict: STANDS.

## Claim 7 — «يره» x3; 90:7 is the inverse of 99:7-8
Count: token search over all verses gives exactly 90:7 (ايحسب ان لم يره احد), 99:7, 99:8. Stands.
Fairness: in 90:7 the pronoun is the person and the seer is "anyone" (tafsirs: God — Ibn Kathir 90:7 «قال مجاهد: اي ايحسب ان لم يره الله»; Razi 90:7 «ايظن ان الله لم يره»), whereas in 99:7-8 the pronoun is the deed and the seer is the doer; the "inverse" is thematic (nobody sees / everyone sees his deed), not grammatical.
Novelty: novelty.py 99:7/99:8 vs 90:7 -> none; grep «لم يره احد|ايحسب» in 99:7-8 tafsirs: none; grep «فمن يعمل|مثقال|الزلزل|يره» in 90:7 tafsirs: only the 90:7 verse itself.
Verdict: STANDS (novel; modest).

## Claim 8 — «مثقال ذرة» x6 with «أصغر من ذلك» and «كتاب مبين» in 10:61 and 34:3
Count: 4:40, 10:61, 34:3, 34:22, 99:7, 99:8 = 6 (also مثقال حبة at 21:47, 31:16 — near-variants). «اصغر» occurs in the Quran only at 10:61 and 34:3 (checked); both end «ولا اكبر الا في كتاب مبين». Pattern correct; the other four مثقال ذرة verses lack it (34:22, 4:40 differ).
Novelty: the stated "Alusi refers 99 to 10:61" is a false positive of novelty.py (probe «وما تكون في» matched «ما تكون في الدنيا»). Reading the 99:7-8 tafsirs: no quote of 10:61 / 34:3 / «اصغر من ذلك» / «كتاب مبين» / «يعزب». What they DO link: Qurtubi 99:7 «وهذا مثل ضربه الله تعالى: انه لا يغفل من عمل ابن ادم صغيرة ولا كبيرة. وهو مثل قوله تعالى: ان الله لا يظلم مثقال ذرة [النساء: ٤٠]» (4:40, and note «صغيرة ولا كبيرة» is the wording of 18:49). 10:61 / 34:3 sides: no mention of 99:7 (grep «فمن يعمل مثقال|99:|الزلزل|يره»: none).
Verdict: STANDS (10:61/34:3 link not in tafsirs). Should cite Qurtubi's 4:40 link as prior art for the مثقال ذرة link in general.

## Claim 9 — «أوحى لها» (99:5) with 41:11 and 84:5
«اوحي لها» occurs only at 99:5 (the claim's near cousins: 16:68 «واوحى ربك الى النحل», 41:12 «واوحى في كل سماء امرها»).
Novelty:
- 41:11 is already in Ibn Ashur 99:5: «وعدي فعل (اوحى) باللام لتضمين (اوحى) معنى قال، كقوله تعالى: ﴿فقال لها وللارض ائتيا طوعا او كرها﴾ [فصلت: ١١]»; also 16:68 in the same passage. Qurtubi 99:5 gives the meaning side: «وقال السدي: اوحى لها اي قال لها. وقال: سخرها»; Mujahid «امرها»; Tabari the same.
- 84:5 (واذنت لربها وحقت, said of the earth after 84:3-4): not linked to 99:5 in any tafsir (grep «اذنت|وحقت|الانشقاق» in 99:5 tafsirs: only Ibn Kathir's 84:3-4 quote under 99:1). So 84:5 is new.
- Missing from the claim and not in any tafsir under 99:5: 41:12 «واوحى في كل سماء امرها» — the only other أوحى addressed to a created cosmic entity.
Verdict: NARROWED. 41:11 not new (Ibn Ashur); 84:5 new; 41:12 should be added.

## T1 — "Surah 99 is not about the Hour" (replacement reading) vs 22:1
22:1-2: «يا ايها الناس اتقوا ربكم ان زلزلة الساعة شيء عظيم / يوم ترونها تذهل كل مرضعة ... وترى الناس سكارى». The only verse that dates a زلزلة names it as the Hour's. 99:1 uses the same root («زلزلت الارض زلزالها»), 99:3 gives the human reaction that 22:2 gives (people see it and are stunned), and 99:4/99:6 have «يومئذ ... يصدر الناس ... ليروا اعمالهم» (reckoning). The same إذا+الأرض passive group (56:4, 84:3, 89:21, claim 1 above) is all Day-of-Judgment (84:6 فملاقيه; 89:23 وجيء يومئذ بجهنم). Tafsir consensus: Tabari 99:1 «اذا زلزلت الارض لقيام الساعة»; Biqa'i 99:1 «زلزلة البعث بعد النفخة الثانية»; Ibn Ashur 99:1 «تنزيل وقوع البعث منزلة الشيء المحقق»; Ibn Ashur also links 99:1 to سورة الحج. The two other passive uses (2:214, 33:11) are worldly trials, so zalzala does not need the Hour — but 99 itself supplies no worldly frame and its ending is reckoning.
Verdict: REFUTED (not supported by 22:1; contradicted by the surah's own «يومئذ/ليروا اعمالهم» and the verse group it belongs to).

## T2 — «أشتاتا» = "by their own choice"
«اشتات» is only in 24:61 and 99:6; the root's other uses (59:14 قلوبهم شتى, 20:53 نبات شتى, 92:4 سعيكم لشتى) mean dispersed/diverse, never "chosen". In 24:61 the choice comes from «ليس عليكم جناح ... او», not from the word (Alusi 24:61: «او اشتاتا اي متفرقين بان ياكل كل منكم وحده»; Ibn Ashur: «الاشتات: الموزعون»). In 99:6 the frame is «يصدر ... ليروا» with «ليروا» passive (Ibn Ashur: «وبني فعل (ليروا) للنائب ... وقد اجمع القراء على ضم التحتية», Biqa'i: «لِيُرَوْا ... يرى الله المحسن منهم والمسيء»); the grouping is by deeds (Qurtubi/Ibn Abbas, Ibn Ashur, Biqa'i above), i.e. assigned, not self-selected. Note the Hafs reading is passive; Qurtubi records a fath reading (ليروا, Hasan/Zuhri/Qatada) but that is about seeing, not choosing.
Verdict: REFUTED / unsupported.

## T3 — «يعمل» = applying a Quranic lexicon, vs 10:61
10:61: «وما تكون في شان وما تتلو منه من قران ولا تعملون من عمل الا كنا عليكم شهودا ... ولا اصغر من ذلك ولا اكبر الا في كتاب مبين». The verse itself separates reciting the Quran (تتلو منه من قرآن) from doing a deed (تعملون من عمل), with God as witness over «عمل» and its record in a «كتاب مبين»; 34:3 and 18:49 (وجدوا ما عملوا حاضرا) show the same: a deed is a weighable thing present at reckoning. 99:7 «يعمل مثقال ذرة خيرا/شرا» takes a weight and خير/شر as objects — conduct measured by a dust-grain, which "applying a lexicon" cannot be (a lexicon use is not weighed, and shar'/sharr deeds include evil acts). Qurtubi 99:7 «لا يغفل من عمل ابن ادم صغيرة ولا كبيرة»; Biqa'i 99:8 «ومن يعمل (اي كائنا من كان)».
Verdict: REFUTED.
