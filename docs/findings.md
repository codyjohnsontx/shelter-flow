# Do Austin's shelter records add up?

Almost entirely, yes. Of 173,812 intakes, 172,777 (99.4%) pair with an outcome. Of 173,775 outcomes, the same 172,777 (99.4%) pair with an intake. Most of the rest are animals who were already there when the records begin or still there when they end. Every row is accounted for in the table below.

The data is Austin Animal Center's public intake and outcome files, 2013-10-01 to 2025-05-05, downloaded 2026-12-10 (UTC). This page is written by `uv run python -m shelter_flow.report`, so edit the template, not this file.

## Where every row went

Each animal's records were put in time order, and each intake was paired with the next outcome. An animal that came back has one visit per stay.

| What happened | Name in the data | Intake rows | Outcome rows |
|---|---|---:|---:|
| Intake paired with the next outcome | `matched` | 172,123 | 172,123 |
| Paired, but the outcome is stamped at or before the intake on the same day | `matched_same_day` | 654 | 654 |
| Intake with no outcome yet when the data ends | `still_in_care` | 960 | 0 |
| Intake with no outcome, too old to believe the animal is still there | `open_too_long` | 8 | 0 |
| Intake followed by another intake with no outcome between | `intake_then_intake` | 25 | 0 |
| Outcome for an animal already in care when the data starts | `in_care_at_start` | 0 | 917 |
| Animal's first record is an outcome, more than a year after the data starts | `outcome_only` | 0 | 10 |
| Outcome after another outcome with no intake between | `outcome_then_outcome` | 0 | 44 |
| Exact copy of another row | `exact_duplicate` | 36 | 26 |
| Same animal, same minute, same kind of record, different details | `same_minute_repeat` | 6 | 1 |
| **Total, same as the raw files** | | **173,812** | **173,775** |

## Animals in care

![Animals in care at the end of each day](animals_in_care.png)

**Do not use the first 365 days (shaded). The count there is too low.** The files begin on 2013-10-01 as if the shelter were empty, so the first day shows 59 animals. At least 917 more were already in the building or in foster: they have an outcome but no intake. 125 of them were still there after 90 days and 33 after 180.

- After the shaded period the count runs from 486 (2015-02-10) to 1,527 (2019-06-19). On 2025-05-04, the last full day, it is 963.
- **This is not a kennel count.** The files have no record of an animal going out to foster, only of leaving for good, so foster animals appear to be included. Kennel use will be lower, and these files cannot say by how much. This is an [open question](start-here.md#open-questions).
- It counts animals at the end of the day, so an animal in and out on the same day is not counted. It includes wildlife and every other species.
- It uses the paired visits plus the 960 animals still in care at the end. Left-over records are not counted.

| Year | Average in care |
|---|---:|
| 2014 | 727 |
| 2015 | 867 |
| 2016 | 942 |
| 2017 | 823 |
| 2018 | 915 |
| 2019 | 1,121 |
| 2020 | 756 |
| 2021 | 776 |
| 2022 | 840 |
| 2023 | 952 |
| 2024 | 974 |
| 2025 | 803 |

2014 covers only the months after the shaded period, and 2025 stops in May.

## Judgment calls, each with a default and an alternative

Each one has a default in place now. The rules are all in `shelter_flow/match.py`. Examples list everything on file for that animal.

### 1. Outcome stamped at or before the intake on the same day: 654 visits

In 410 of these the outcome time is midnight, which looks like "time not entered". In 225 there is a real clock time earlier than the intake, and in 19 both have the same minute.

- A531969, dog: outcome 2015-11-13 00:00 (Return to Owner); intake 2015-11-13 12:18 (Owner Surrender)
- A533243, dog: outcome 2016-12-20 00:00 (Return to Owner); intake 2016-12-20 16:50 (Stray); intake 2017-02-24 11:52 (Stray); outcome 2018-02-13 16:27 (Adoption)

- **Now:** treat it as one visit that began and ended that day, but only when both records would otherwise be left over.
- **Alternative:** leave both unpaired. The animal would then look like it never left.

### 2. Two intakes with no outcome between them: 25 intakes

For 25 of them, the same animal also has an extra outcome (call 3). That suggests two overlapping visits, or an outcome entered late.

- A676638, cat: intake 2014-04-12 18:18 (Owner Surrender); intake 2014-04-17 13:09 (Owner Surrender); outcome 2014-04-17 13:13 (Adoption); outcome 2014-04-20 15:29 (Adoption)
- A680834, cat: intake 2014-06-08 15:02 (Stray); intake 2014-06-12 07:31 (Stray); outcome 2014-06-13 08:00 (Transfer); outcome 2014-06-13 18:48 (Transfer)

- **Now:** the newer intake gets the outcome and the older one is left over. This gives the shorter stay.
- **Alternative:** give the first outcome to the first intake and the second outcome to the second. This gives longer stays and would use up the left-over records, but the animal would be in care twice on the days that overlap.

### 3. Two outcomes with no intake between them: 44 outcomes

- A561806, dog: intake 2017-06-05 11:36 (Stray); intake 2017-06-05 11:36 (Stray); outcome 2017-06-05 15:31 (Return to Owner); outcome 2017-06-05 18:09 (Return to Owner)
- A672744, dog: intake 2014-02-17 17:10 (Public Assist); intake 2014-02-17 17:10 (Owner Surrender); outcome 2014-02-28 18:25 (Return to Owner); outcome 2014-04-17 17:09 (Euthanasia)

- **Now:** the first outcome ends the visit and the later one is left over.
- **Alternative:** use the last outcome, as if the first was entered by mistake or fell through.

### 4. How long can an animal wait with no outcome? 8 intakes set aside

- A636629, cat: intake 2014-09-07 16:31 (Stray)
- A645513, cat: intake 2015-05-18 07:30 (Stray)

- **Now:** an intake still open after 5 years is treated as a lost record, not an animal in care. The longest completed stay in the data is 1,913 days; the typical one is 6.
- **Alternative:** a shorter limit such as one year. The newer files argue against it. 38 intakes had been open for more than a year, and 27 of those appear in the newer system with the same name and arrival date, so those animals were almost certainly still there. Of the 8 set aside, 0 appear there.

### 5. Outcome with no intake: already there, or a lost intake? 917 and 10 outcomes

These are examples of the 10:

- A620557, cat: outcome 2015-06-22 13:08 (Euthanasia)
- A622036, cat: outcome 2014-12-16 12:41 (Euthanasia)

- **Now:** if an animal's first record is an outcome in the first 365 days, it was already in care at the start. Later than that, the intake is called missing. As a check, animal IDs appear to be handed out in order, and 0 of the 917 have an ID newer than the first day's intakes.
- **Alternative:** allow more than a year, since a few animals do stay that long.

### 6. Same animal, same kind of record, same minute, different details: 7 rows

- A672744, dog: intake 2014-02-17 17:10 (Public Assist); intake 2014-02-17 17:10 (Owner Surrender); outcome 2014-02-28 18:25 (Return to Owner); outcome 2014-04-17 17:09 (Euthanasia)
- A860875, cat: intake 2022-07-05 11:26 (Stray); intake 2022-07-05 11:26 (Owner Surrender); outcome 2022-07-28 00:00 (Adoption); outcome 2022-08-26 16:39 (Adoption)

- **Now:** keep the first one in the file and set the other aside.
- **Alternative:** keep the second, in case it is the correction. This can change the intake type.

### 7. Exact copies: 62 rows

There are 36 copied intakes and 26 copied outcomes, identical in every field.

- A681446, other: intake 2014-06-16 16:38 (Wildlife); intake 2014-06-16 16:38 (Wildlife); outcome 2014-06-16 17:12 (Euthanasia); outcome 2014-06-16 17:14 (Euthanasia)
- A695798, cat: intake 2015-01-23 11:48 (Owner Surrender); intake 2015-01-23 11:48 (Owner Surrender); outcome 2015-01-23 12:34 (Euthanasia); outcome 2015-01-23 12:34 (Euthanasia)

- **Now:** count the record once.
- **Alternative:** treat a copy as a real second event where the animal has a spare record on the other side. The second outcome may belong to a later visit.

### 8. Outcomes with no type: 46 rows

- A679066, other: outcome 2014-05-16 00:00 (blank); intake 2014-05-16 10:58 (Wildlife)
- A671017, other: intake 2014-01-17 12:46 (Wildlife); outcome 2014-01-20 08:27 (blank)

- **Now:** believe the date and count the animal as gone, with the reason left blank.
- **Alternative:** ignore these outcomes until a reason is known.

## Smaller things to know

- 3,788 outcomes are stamped exactly midnight and 2,157 exactly 9:00 AM. Those look like filled-in times. Trust the day, not the hour.
- Some midnight outcomes carry a "-05:00" time zone ending, even in winter when Austin is at -06:00. It is ignored and the date is kept as written.
- Species disagrees between intake and outcome in 0 paired visits.
- Outcomes include animals that died, were disposed of, or went missing. All count as no longer in care.

## Why the newer files are left out

Austin changed software on 2025-05-05. The newer files (20,267 intakes, 20,656 outcomes) run from 2025-05-04 20:45 to 2026-12-10 in this download and are still being updated, so these numbers change with each download. They do not join cleanly:

- **Animals got new ID numbers.** 0 IDs appear in both systems, so a returning animal cannot be recognised.
- **Animals in care during the switch cannot be followed by ID.** The new outcomes include 935 animals that arrived before the switch, and 913 of those arrival dates have lost their time of day. The old files show 968 intakes with no outcome, a similar number. Matching by name and arrival date links 616 of them. That is useful as a check but too loose to build on, because many animals have no name.
- **The two systems overlap slightly.** 6 new intakes are dated before the old files end, so some arrivals may be in both.
- **The columns mean different things.** Intake types, outcome types and species lists were all replaced. For example, "Kitten" and "Puppy" are now species, and dead-on-arrival animals have their own outcome. How they line up is an [open question](start-here.md#open-questions).
- **The city's site lists no license for the newer files.** The older ones are marked public domain. Check this before relying on them.
