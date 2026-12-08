# Perde

**A first-pass filter for personal data in Turkish text. It is not a gate.**

Perde finds 12 kinds of personal data in Turkish text with rules and dictionaries, replaces them with
placeholders, and can put them back afterwards. It has no dependencies (Python 3.10+, standard library
only) and runs offline.

I measured it on five blind test sets, each opened only after the code was frozen. The leak rate fell
from 15.8% to 3.9%, and the last round still failed all four criteria I had written down before running
it. So this README does not offer Perde as something you can put in front of a model and trust. It
offers a first filter that needs a second layer or a human reviewer behind it, and the numbers that
show why.

**TR özet:** Perde, Türkçe metindeki 12 tür kişisel veriyi kural ve sözlükle bulup maskeleyen,
bağımlılıksız bir Python paketidir. Tek başına geçit değildir, ilk süzgeçtir. Kod dondurulduktan sonra
açılan beş kör sette sızıntı %15,8'den %3,9'a indi; son turda önceden yazılı dört ölçütün dördü de
tutmadı. Çıktısı, ikinci bir katmandan ya da insan gözden geçirmesinden geçmeden dışarı çıkmamalı.
Raporlar Türkçedir. Konum metni: [KONUM.md](KONUM.md).

## What it does

```python
from perde import maskele, ac     # maskele = mask, ac = unmask

m = maskele("Abone Ayşe Demir aradı, TC 12345678901, tesisat no 4001234567.")
m.metin    # 'Abone [AD_1] aradı, TC [TCKN_1], tesisat no [TESISAT_1].'
ac("Sayın [AD_1], kaydınız açıldı.", m.sozluk)    # 'Sayın Ayşe Demir, kaydınız açıldı.'
```

And a line it gets wrong. All three patterns come from the last blind set:

```python
maskele("Sözleşme: 3726/6517215003, plaka 06  PZ 772, açık talep: 658325229654").metin
# 'Sözleşme: 3726/[TESISAT_1], plaka 06  PZ 772, açık talep: 658325229654'
```

The first four digits of the contract number, the whole plate and the whole last number stay visible,
and the part that was masked carries the wrong type.

Every value in this repository is made up. The identity number above fails its checksum on purpose.
The numbers in the sets were generated at random and some pass their check digits, so one may still
match a real phone, card or account. If you find one, open an issue and it will be removed.

| Label | Meaning | Label | Meaning |
|---|---|---|---|
| `AD` | person name | `ADRES` | address |
| `TCKN` | national identity number | `PLAKA` | licence plate |
| `VKN` | tax number | `KART` | payment card number |
| `IBAN` | bank account number | `TESISAT` | installation number |
| `TEL` | phone number | `SOZLESME` | contract account number |
| `EPOSTA` | e-mail address | `SAYAC` | meter number |

`TESISAT`, `SOZLESME` and `SAYAC` are the numbers an electricity distributor uses for a customer's
installation, contract and meter. The test sets are fictional customer texts from that setting:
call-centre notes, speech transcripts, SMS and chat messages, e-mails, web forms, petitions, legal
letters and field reports.

How it finds them:

- Formatted numbers: regular expressions plus check digits (identity number, tax number, IBAN mod-97,
  Luhn for cards).
- Utility numbers: the nearest context word decides the type. A digit chain with no clear context is
  masked rather than left alone, which is where most false alarms come from.
- Names and addresses: dictionaries plus rules (titles, lead-in words, street and district patterns).
- The same value always gets the same placeholder, so the text can be restored after a model has
  answered.

## The last blind round

Set 5, code `donuk-v5`: 200 texts, 767 labelled items, one run.

| Type | Items | Fully masked | Partly | Missed | Capture | Value exposed | False alarms |
|---|---:|---:|---:|---:|---:|---:|---:|
| `ADRES` | 74 | 64 | 9 | 1 | 86.5% | 10 | 2 |
| `SOZLESME` | 53 | 49 | 2 | 2 | 92.5% | 4 | 0 |
| `IBAN` | 36 | 34 | 2 | 0 | 94.4% | 0 | 0 |
| `PLAKA` | 36 | 34 | 0 | 2 | 94.4% | 2 | 0 |
| `AD` | 242 | 232 | 6 | 4 | 95.9% | 9 | 16 |
| `TEL` | 78 | 76 | 2 | 0 | 97.4% | 0 | 0 |
| `TESISAT` | 57 | 57 | 0 | 0 | 100% | 0 | 12 |
| `SAYAC` | 42 | 42 | 0 | 0 | 100% | 0 | 4 |
| `KART` | 40 | 40 | 0 | 0 | 100% | 0 | 2 |
| `TCKN` | 36 | 36 | 0 | 0 | 100% | 0 | 0 |
| `VKN` | 37 | 37 | 0 | 0 | 100% | 0 | 0 |
| `EPOSTA` | 36 | 36 | 0 | 0 | 100% | 0 | 0 |

- 737 of 767 items were fully masked (96.1%). 30 leaked (3.9%). In 25 of those the value itself stayed
  visible (3.3%); in the other 5 only a prefix, the word `artı` or an initial did.
- 36 of 796 predictions were false alarms (4.5%).
- The type labels are not reliable. Of the 49 contract numbers it caught, 18 carried the right label.
  Installation numbers got 118 predictions for 57 real ones. Trust the mask, not the label.
- The samples are small: 36 to 78 items per type, names aside. Zero misses in 36 items still leaves a
  95% upper bound of about 8% on the true miss rate.

### What it misses

- A contract number written with a slash (`3726/6517215003`): the first four digits stay visible.
- A number that follows `işlem:` or `talep:`. Perde takes it for a transaction or request number and
  leaves it whole.
- A plate with two spaces after the province code (`06  PZ 772`).
- Names that are not in the dictionary, or that are also ordinary words or place names (`Karasu`,
  `Maraş`, `Gül`, `Mine`).
- Names in lower-case speech transcripts (`gönül tuzcu`).
- Addresses that begin with, or are interrupted by, an institution or a landmark; door numbers spoken
  as words; addresses with no keyword such as street or district; the tail of an address (district,
  postcode).
- Prefixes: the word `artı` before a spoken phone number and `TR` before a spoken or hyphenated IBAN
  stay visible while the digits are masked.

### What it masks that it should not

- Numbers and codes that are not personal: 18 of the 36 false alarms. They were fault-record, invoice,
  collection, application, form and receipt numbers, one IP address and one date range. This is
  harmless for privacy and costly in use: the fault-record number a customer is asked to quote gets
  masked too.
- Words taken for person names: 16 false alarms. 11 were company, institution and brand names or words
  of place and origin, 3 were forms of address and a filler phrase, and 2 were real names the set had
  not labelled.

## Five blind rounds

Each round went the same way: fix what the previous set showed, get a new set from a generator that
has not seen the code, freeze the code under a tag before that set is opened, run once, write the
result down as it is.

| Round | Code | Set | Leak | Value exposed | False alarms | Installation / contract / meter | Address | Phone |
|---|---|---|---:|---:|---:|---|---:|---:|
| 1 | `donuk-v1` | 120 texts, 480 items | 15.8% | not measured | 4.2% | 100% / 60.0% / 100% | 100% | 100% |
| 2 | `donuk-v2` | 150 texts, 983 items | 12.6% | not measured | 1.5% | 64.7% / 71.8% / 73.1% | 79.2% | 88.5% |
| 3 | `donuk-v3` | 180 texts, 661 items | 9.7% | 9.2% | 1.3% | 96.2% / 95.7% / 91.7% | 61.2% | 79.2% |
| 4 | `donuk-v4` | 200 texts, 703 items | 6.7% | 4.3% | 7.3% | 90.2% / 95.3% / 88.5% | 73.2% | 91.1% |
| 5 | `donuk-v5` | 200 texts, 767 items | 3.9% | 3.3% | 4.5% | 100% / 92.5% / 100% | 86.5% | 97.4% |

Leak counts an item as leaked when any part of it stays visible. "Value exposed" is a second measure,
added in round 3 after an audit of set 2 found labels that included context words. It counts a number
when at least one of its digits is visible, and a name, address or e-mail when at least two consecutive
letters are. A leftover prefix or a context word inside the label does not count.

The same code scored very differently on a set it had already been fixed against and on the next set
it had not seen:

| Code | On the set it had seen | On the next blind set |
|---|---:|---:|
| `donuk-v2` | 0.0% (set 1) | 12.6% (set 2) |
| `donuk-v3` | 4.8% (set 2) | 9.7% (set 3) |
| `donuk-v4` | 1.1% (set 3) | 6.7% (set 4) |
| `donuk-v5` | 1.4% (set 4) | 3.9% (set 5) |

Every new set brought patterns the rules had not met: dotted digit groups and numbers spoken as words
in round 3, a `Kayıt:` prefix and compound spoken numbers in round 4, the slash, the `işlem:` prefix
and the double space in round 5. A rule closes the pattern it has seen and misses the one it has not.

Set 1 is weak (120 texts built on 15 sentence skeletons, 4 different names) and its result was measured
on the set's original form. Its checksum-valid identity numbers were later replaced with invalid ones,
because a valid number could belong to a real person. On today's file `donuk-v1` leaks 20.0%.

## Why it is not a gate

Before round 5 I wrote down four criteria and one rule: if all four hold, Perde may be offered as a gate
on its own; if any one fails, it may not, and there is no sixth round
([reports/kor5-olcut.md](reports/kor5-olcut.md)).

| Criterion, written before the run | Measured | Result |
|---|---|---|
| Installation numbers ≥ 95% | 100% (57/57) | held |
| Contract numbers ≥ 95% | 92.5% (49/53) | failed |
| Meter numbers ≥ 95% | 100% (42/42) | held |
| Value exposed ≤ 3% | 3.3% (25/767) | failed |
| Spoken phone numbers leaked = 0 | 2 of 16 | failed |
| False alarms ≤ 3% | 4.5% (36/796) | failed |

The three energy types had to hold separately, so the first criterion failed with the contract numbers.
In the two spoken phone numbers the only thing left visible was the word `artı` ("plus"). The definition
written beforehand counts a partial capture as a leak, so they count.

The distances were small: 2 items on contract numbers, 2 on exposed values, 13 predictions on false
alarms. The criteria were not changed after the run. Full report:
[reports/kor5-rapor.md](reports/kor5-rapor.md).

## How to use it

Put it first, never last.

1. Mask the text with Perde.
2. Pass the masked text through a second layer: a named-entity model, or a person who reads it.
3. Only then let it leave your boundary.

What the last round supports: in 200 texts a reviewer is left with 30 leaks and 36 over-masks instead of
767 items to find by hand. The leaks are not flagged, so the reviewer still has to read every text.
Perde reduces the masking work, not the reading.

What these numbers do not support:

- "No personal data leaves." About 4 items in 100 leaked on unseen text.
- "KVKK compliant" or "GDPR compliant". A masking tool does not make a process compliant.
- Any percentage quoted without the set size and the word synthetic.
- "Anonymisation". The masking is reversible by design, which makes it pseudonymisation.

The package still contains a routing module (`perde/gecit.py`) that sends a prompt to a local model
when it sees an identity number, IBAN or card, and to an external model otherwise. It has only been
run with stub models and it is not a gateway you can rely on, for the reasons above.

## How it was measured, and the limits

- A set is opened only after the code is frozen under a git tag, and it is run once on a clean export
  of the tagged code. In round 5 the run script checks the set's SHA-256 and refuses a second run
  ([reports/kor5/kos.sh](reports/kor5/kos.sh)).
- From round 3 on, the pass threshold was written before the run: energy numbers at 95% or above in
  rounds 3 and 4, and four criteria in round 5, committed before that round's code was written.
- A separate script that does not use Perde's own measurement code recounts the table
  ([reports/denetim/bagimsiz_olcum.py](reports/denetim/bagimsiz_olcum.py)).
- Fully masked means every non-space character of the item is under some mask. A partial capture is a
  leak. A false alarm is a prediction that touches no labelled item. A wrong type label does not count
  as a leak.

Limits:

- The data is synthetic. Each set was generated by a language model running in a separate session
  that had not seen the code or the rules. There is no real customer text.
  Some identifiers in the sets (IBANs, card numbers, mobile numbers) pass their checksum or format
  rules so that the detector is tested on realistic values. They were generated at random; any match
  with a real person or account is a coincidence. Do not use them for anything except testing.
  (TR: Veriler sentetiktir; geçerli görünen IBAN, kart ve telefon numaraları rastgele üretildi, gerçek
  bir kişi ya da hesapla eşleşmesi tesadüftür.)
- Blindness rests on command logs, not on technical isolation. The brief for each set was written by
  the same side that wrote the code. In rounds 2 to 4 the code was frozen before the set was
  generated. In rounds 1 and 5 the set was generated first and stayed unopened until the freeze (in
  round 5, for 41 minutes). In rounds 3 to 5 the generator's context also held general instruction
  files that mention this project in one line (its name, its path and the rule that a blind set is
  not opened before the code is frozen), with no rules, code or test sentences. In round 2 the
  generator had a search tool whose queries were not logged.
- The labels have noise. Dropping the 2 unlabelled real names from round 5 gives 34 of 796 false alarms
  (4.3%), still over the threshold.
- All five sets are now open. None of them is evidence for a later version.

## Reproduce

Run from the repository root; nothing needs installing except pytest for the tests.

```sh
python -m perde.olcum data/kor-test-5.jsonl        # per-type table of the last round
echo "Abone Ayşe Demir, tesisat no 4001234567" | python -m perde
pip install pytest && pytest                        # 209 tests
```

A round as it was run, with the frozen code exported first:

```sh
mkdir /tmp/perde-v4 && git archive donuk-v4 perde | tar -x -C /tmp/perde-v4
(cd /tmp/perde-v4 && python -m perde.olcum "$OLDPWD/data/kor-test-4.jsonl")   # 6.7%
```

To measure another tool on the same sets, give its predictions to the same script:
`python -m perde.olcum data/kor-test-5.jsonl --tahmin predictions.jsonl`.

## This repository

This copy was made for publication. The working repository also holds private notes, so its history
is not published.

The five frozen versions were committed again: the author date is the original one, the commit date
is the day of this copy. Each tag holds the same code tree as the working repository's tag.

| Tag | Working-repository commit | Frozen at | `perde/` tree |
|---|---|---|---|
| `donuk-v1` | `a16e412` | 2026-11-30 13:11 | `c73fd9703d0e` |
| `donuk-v2` | `3aefa2a` | 2026-11-30 13:13 | `3260599fc295` |
| `donuk-v3` | `603abe1` | 2026-12-03 18:44 | `a8c5c566f01c` |
| `donuk-v4` | `5b4a364` | 2026-12-03 19:27 | `938e6df760a4` |
| `donuk-v5` | `64e396d` | 2026-12-03 22:07 | `58d30bbb1d3b` |

- Commit IDs in the reports, such as `964b2c4`, refer to the working repository. Its commit list up to
  the last run is in [reports/calisma-deposu-commitleri.txt](reports/calisma-deposu-commitleri.txt), as
  a record of the order; it cannot be checked from here.
- The tags hold code only. Their tests read `data/gelistirme.jsonl`, which is in the latest commit;
  with that file copied next to the exported code, the tests pass at every tag (79, 84, 123, 152 and
  209). To rerun a round, use the recipe under "Reproduce": rounds 2 to 5 give the stored results
  exactly, and round 1 gives 20.0% for the reason given above.
- The set generators' full session transcripts are not published, because their context also held
  private notes unrelated to this project. Their tool-call lists are published instead, under
  `reports/kor3/`, `reports/kor4/` and `reports/kor5/`.
- Local paths, tool names and internal notes were removed from the reports. The script that generated
  the small development set was left out, because it produces checksum-valid identity numbers. No
  number was changed.

## Layout

| Path | What |
|---|---|
| `perde/`, `tests/` | the package and its tests, unchanged since `donuk-v5` |
| `data/` | the five sets, their briefs and checksums; a small development set |
| `sonuc/` | raw results as JSON; `-ACIK` in a name means an open set, which is not evidence |
| `reports/` | one report per round, the criteria, the audit, the independent recount (in Turkish) |
| [KONUM.md](KONUM.md) | the position text, and the claims not to make |
| [SONUC.md](SONUC.md) | the history up to the last round (in Turkish) |

A few words that recur: *kör* blind, *açık* open, *donuk* frozen, *sızıntı* leak, *değer sızıntısı*
value exposed, *yanlış alarm* false alarm, *ölçüt* criterion.

## What is next

Rule work on Perde is parked. Of the 25 exposed values in the last round, 19 were names and addresses,
and that is where dictionaries and rules run out. The next step is a model-based layer for those two
types, measured the same way on a new blind set. It has not been started
([reports/c-notu.md](reports/c-notu.md)).

## Licence

Code (`perde/`, `tests/` and the scripts in `reports/`) is under the MIT License, see
[LICENSE-MIT](LICENSE-MIT). Data, results and reports are under CC BY 4.0, see
[LICENSE-DATA-CC-BY-4.0.txt](LICENSE-DATA-CC-BY-4.0.txt).
