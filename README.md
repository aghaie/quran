# قرآن با قرآن · Quran by Quran

قرائتِ کاملِ قرآن، سوره به سوره، **فقط با خودِ قرآن**: معنای هر واژه از آیه‌های دیگرِ قرآن، هر شمارش با ابزار، هر ادعا با برچسبِ اطمینان، و هر یافته پس از آزمونِ رد.

*A complete reading of the Quran, surah by surah, using only the Quran itself. Every word meaning comes from other Quranic verses, every count comes from a tool, every claim carries a confidence label, and every finding must survive a refutation test. Work language: Persian. English summary at the bottom.*

## وضعِ کار

- **هر ۱۱۴ سوره ترجمهٔ واژه‌نامه‌ای دارند.** ۲۱ تا ۹۷ با روالِ مترجم، پیوندیاب و ردکنندهٔ جدا ترجمه شده‌اند و هنوز سطر به سطر بازبینی نشده‌اند. جدول: [method/readings/PROGRESS.md](method/readings/PROGRESS.md)
- گواهِ بیرونی (لغت، شعرِ کهن، کتیبه، سامی، و برای واژه‌های دخیل جفری): در ردیف‌های «بیرون از قرآن» در [method/mizan.md](method/mizan.md). برچسبِ قرآنی را عوض نمی‌کند.
- یافته‌ها به زبانِ ساده: [method/readings/README.md](method/readings/README.md)
- واژه‌نامهٔ سنجیده (خروجیِ اصلی): [method/quran-lexicon.md](method/quran-lexicon.md)

## چرا به کمک نیاز داریم

هر سوره با یک دستیارِ هوش مصنوعی (Claude، GPT، Gemini و …) خوانده می‌شود و زمان و اعتبار می‌خواهد. این پروژه تا این‌جا با منابعِ یک نفر پیش رفته است. اگر به یک دستیارِ کدنویس دسترسی داری (Claude Code، Codex، Gemini CLI، Cursor و مانندِ آن)، می‌توانی یک سوره بخوانی یا یافته‌ای را بیازمایی و نتیجه را pull request کنی.

👈 **راهنما و پرامپتِ آماده: [CONTRIBUTING.md](CONTRIBUTING.md)**

## پنج قاعده

1. **داور خودِ قرآن است.** تفسیر، روایت و لغت‌نامه منبعِ معنا نیستند. لغت (Lane) فقط وقتی می‌آید که قرآن ساکت است، و جدا نشان داده می‌شود.
2. **هیچ نقل و شمارشی از حافظه نمی‌آید.** هر نقلِ عربی را `scripts/vcheck.py` با متن می‌سنجد و هر «فقط N بار» با ابزار شمرده می‌شود.
3. **هر ادعا یک برچسب دارد:** علم / ظن قوی / ظن / ظن ضعیف / ناشناخته / رد.
4. **هیچ یافته‌ای بی آزمونِ رد ثبت نمی‌شود.**
5. **جایی که قرآن ساکت است، می‌نویسیم «ناشناخته».**

## نقشهٔ ریپو

| پوشه | چه دارد |
|---|---|
| `method/readings/` | قرائتِ هر سوره (`NNN.md`)، دستورِ ثابت (`BRIEF.md`)، شگردها (`TECHNIQUES.md`)، پرسش‌های باز (`OPEN.md`) |
| `method/mizan/` | حکم‌های واژگانی (`verdicts.jsonl`) و پرونده‌های واژه |
| `method/net/` | شبکهٔ پیوندِ آیه‌ها (`links.tsv`) |
| `method/fix/` | متنِ قرآن (`quran.txt`) و صرفِ Quranic Arabic Corpus (`morphology.txt`) |
| `scripts/` | ابزارها: `qtool`، `swords`، `chance`، `window`، `packet`، `candidates`، `vcheck`، `vadd`، `mbuild` |
| `youtube/`، `posts.*`، `kb/` | گفتار و پست‌های کانالِ Marvelous Quran (دکتر هانی عطشان) و ترجمهٔ فارسیِ آن‌ها؛ **شاهد، نه داور** |
| `.claude/skills/` | دستورِ کار برای Claude Code (`quran-mizan`، `quran-method`) |

## سرچشمه‌ها و مجوز

[NOTICE.md](NOTICE.md) را ببین.

---

## English summary

This repo reads the Quran using only the Quran. For each word, the meaning is taken from its other occurrences in the Quran. Every count is produced by a script, never from memory. Every claim gets a label (certain / strong / probable / weak / unknown / refuted), and every finding goes through a refutation test before it is recorded. Classical tafsir and the lectures of Dr. Hany Atchan (Marvelous Quran) are kept as **witnesses, not judges**.

All 114 surahs now have a lexicon-based translation. Surahs 21–97 were translated by agents with a separate refuter and have not yet been reviewed line by line. If you have an AI coding agent (Claude Code, Codex, Gemini CLI…), you can review a surah or test a finding and send a pull request. See [CONTRIBUTING.md](CONTRIBUTING.md), which includes a ready-to-paste prompt. Arabic is required to review the output; the write-up is in Persian.
