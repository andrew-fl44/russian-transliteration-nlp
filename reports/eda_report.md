# EDA Report: Russian-to-English Transliteration
## Dataset
- Source: Kaikki.org Russian machine-readable dictionary / Wiktextract.
- Raw JSONL entries read: 441,629.
- Valid transliteration pairs extracted: 990,809.
- Train / validation / test split: 792,648 / 99,081 / 99,080.

## Pre-processing Done
- Kept only Cyrillic Russian inputs.
- Kept rows with available Latin romanized forms.
- Lowercased input and target text.
- Removed stress marks and normalized common Latin diacritics.
- Removed duplicate Russian-Latin pairs.
- Added input and target length columns.

## Length Summary
- Russian input length: {'min': 1, 'max': 65, 'mean': 10.53, 'median': 10, 'p90': 15, 'p95': 16}.
- Latin target length: {'min': 1, 'max': 74, 'mean': 12.13, 'median': 12, 'p90': 18, 'p95': 19}.

## Top Part-of-Speech Categories in Extracted Pairs
- verb: 571,974
- noun: 253,496
- adj: 132,044
- name: 28,801
- adv: 1,880
- num: 877
- pron: 693
- intj: 442
- phrase: 389
- det: 213

## Top Russian Characters
а:929780, о:873026, е:821065, и:768643, в:611842, р:550138, н:539376, с:495327, т:493230, м:449309, у:374320, л:365249, п:314971, к:290507, я:259048, д:254401, ш:237151, ы:209054, б:187182, з:185320

## Top Latin Characters
a:1188852, s:1098758, y:978662, o:918809, e:816340, i:768637, t:751606, h:748478, v:647136, u:557518, r:550137, n:539443, m:449334, k:405539, l:365254, p:314958, z:258871, d:254400, b:187188, g:119307

## Dataset Preview
| Russian | Latin | POS | Source | Input length | Target length |
|---|---|---|---|---:|---:|
| а | a | noun | lemma | 1 | 1 |
| а ведь | a ved | adv | lemma | 6 | 5 |
| а как же | a kak zhe | adv | lemma | 8 | 9 |
| а на хуя | a na khuya | intj | lemma | 8 | 10 |
| а нахуя | a nakhuya | intj | form | 7 | 9 |
| а не то | a ne to | phrase | lemma | 7 | 7 |
| а то | a to | phrase | lemma | 4 | 4 |
| а-а | a-a | intj | form | 3 | 3 |
| а-а-а | a-a-a | intj | lemma | 5 | 5 |
| а-ля фуршет | a-lya furshet | noun | lemma | 11 | 13 |

## First Conclusion
The first extraction produced a real supervised dataset for the transliteration task. The next step is to inspect more examples manually, confirm the target romanization quality, and then train a baseline model.
