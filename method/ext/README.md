# منبع‌های بیرونی (شاهد، نه داور — م۰، P5)

| فایل | چیست | کاربرد | هشدار |
|---|---|---|---|
| `uthmani.txt` | متنِ قرآن با رسم‌الخطِ عثمانی (Tanzil، txt-2) | آزمون‌های املایی (P14) | همان متن؛ فقط املا |
| `lexicon.sqlite` (در git نیست، ۲۶۵MB) + `lane.py` | Lane's Arabic-English Lexicon، گردآمده از لسان‌العرب، تاج‌العروس، صحاح، قاموس… | معنای لغویِ پیش از تفسیر | **منبعِ هر معنا را جدا کن.** نشانه‌های T, S, M, K, A, Msb, L, TA, Lth = لغت‌شناس = شاهد. نشانه‌های Bd (بیضاوی)، Jel (جلالین)، Kur، و «(assumed tropical:)» = برگرفته از تفسیر = در برابرِ استاد دوری‌اند و شاهد شمرده نمی‌شوند |
| `bdb.xml`, `strong.xml` | واژه‌نامه‌های عبریِ Brown-Driver-Briggs و Strong (openscriptures) | فقط نام‌های خاص و وام‌واژه‌های احتمالی (جبریل، اسرائیل، هارون، زبور…) | «بیرون از قرآن». هرگز داوری را تعیین نمی‌کند |

دریافتِ دوبارهٔ Lane: `curl -sL -o lane.zip https://github.com/laneslexicon/LexiconDatabase/raw/master/lexicon.sqlite.zip && unzip lane.zip`
