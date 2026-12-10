# Do Austin's shelter records add up?

Almost entirely, yes. Of {intakes} intakes, {paired} ({paired_intake_share}) pair with an outcome. Of {outcomes} outcomes, the same {paired} ({paired_outcome_share}) pair with an intake. Most of the rest are animals who were already there when the records begin or still there when they end. Every row is accounted for in the table below.

The data is Austin Animal Center's public intake and outcome files, 2013-10-01 to 2025-05-05, downloaded {downloaded} (UTC). This page is written by `uv run python -m shelter_flow.report`, so edit the template, not this file.

## Where every row went

Each animal's records were put in time order, and each intake was paired with the next outcome. An animal that came back has one visit per stay.

| What happened | Name in the data | Intake rows | Outcome rows |
|---|---|---:|---:|
{table}
| **Total, same as the raw files** | | **{intakes}** | **{outcomes}** |

## Animals in care

![Animals in care at the end of each day](animals_in_care.png)

**Do not use the first {start_days} days (shaded). The count there is too low.** The files begin on 2013-10-01 as if the shelter were empty, so the first day shows {first_day} animals. At least {in_care_at_start} more were already in the building or in foster: they have an outcome but no intake. {start_90} of them were still there after 90 days and {start_180} after 180.

- After the shaded period the count runs from {low} ({low_day}) to {high} ({high_day}). On {last_day}, the last full day, it is {last_count}.
- **This is not a kennel count.** The files have no record of an animal going out to foster, only of leaving for good, so foster animals appear to be included. Kennel use will be lower, and these files cannot say by how much. This is an [open question](start-here.md#open-questions).
- It counts animals at the end of the day, so an animal in and out on the same day is not counted. It includes wildlife and every other species.
- It uses the paired visits plus the {still_in_care} animals still in care at the end. Left-over records are not counted.

| Year | Average in care |
|---|---:|
{by_year}

2014 covers only the months after the shaded period, and 2025 stops in May.

## Judgment calls, each with a default and an alternative

Each one has a default in place now. The rules are all in `shelter_flow/match.py`. Examples list everything on file for that animal.

### 1. Outcome stamped at or before the intake on the same day: {matched_same_day} visits

In {same_day_no_time} of these the outcome time is midnight, which looks like "time not entered". In {same_day_earlier} there is a real clock time earlier than the intake, and in {same_day_same_minute} both have the same minute.

{examples_same_day}

- **Now:** treat it as one visit that began and ended that day, but only when both records would otherwise be left over.
- **Alternative:** leave both unpaired. The animal would then look like it never left.

### 2. Two intakes with no outcome between them: {intake_then_intake} intakes

For {nested} of them, the same animal also has an extra outcome (call 3). That suggests two overlapping visits, or an outcome entered late.

{examples_intakes}

- **Now:** the newer intake gets the outcome and the older one is left over. This gives the shorter stay.
- **Alternative:** give the first outcome to the first intake and the second outcome to the second. This gives longer stays and would use up the left-over records, but the animal would be in care twice on the days that overlap.

### 3. Two outcomes with no intake between them: {outcome_then_outcome} outcomes

{examples_outcomes}

- **Now:** the first outcome ends the visit and the later one is left over.
- **Alternative:** use the last outcome, as if the first was entered by mistake or fell through.

### 4. How long can an animal wait with no outcome? {open_too_long} intakes set aside

{examples_too_long}

- **Now:** an intake still open after {open_years} years is treated as a lost record, not an animal in care. The longest completed stay in the data is {longest_stay} days; the typical one is {median_stay}.
- **Alternative:** a shorter limit such as one year. The newer files argue against it. {year_old} intakes had been open for more than a year, and {year_old_linked} of those appear in the newer system with the same name and arrival date, so those animals were almost certainly still there. Of the {open_too_long} set aside, {too_long_linked} appear there.

### 5. Outcome with no intake: already there, or a lost intake? {in_care_at_start} and {outcome_only} outcomes

These are examples of the {outcome_only}:

{examples_outcome_only}

- **Now:** if an animal's first record is an outcome in the first {start_days} days, it was already in care at the start. Later than that, the intake is called missing. As a check, animal IDs appear to be handed out in order, and {start_new_ids} of the {in_care_at_start} have an ID newer than the first day's intakes.
- **Alternative:** allow more than a year, since a few animals do stay that long.

### 6. Same animal, same kind of record, same minute, different details: {same_minute_repeat} rows

{examples_repeat}

- **Now:** keep the first one in the file and set the other aside.
- **Alternative:** keep the second, in case it is the correction. This can change the intake type.

### 7. Exact copies: {exact_duplicate} rows

There are {duplicate_intakes} copied intakes and {duplicate_outcomes} copied outcomes, identical in every field.

{examples_duplicate}

- **Now:** count the record once.
- **Alternative:** treat a copy as a real second event where the animal has a spare record on the other side. The second outcome may belong to a later visit.

### 8. Outcomes with no type: {blank} rows

{examples_blank}

- **Now:** believe the date and count the animal as gone, with the reason left blank.
- **Alternative:** ignore these outcomes until a reason is known.

## Smaller things to know

- {no_time} outcomes are stamped exactly midnight and {nine_am} exactly 9:00 AM. Those look like filled-in times. Trust the day, not the hour.
- Some midnight outcomes carry a "-05:00" time zone ending, even in winter when Austin is at -06:00. It is ignored and the date is kept as written.
- Species disagrees between intake and outcome in {species_differs} paired visits.
- Outcomes include animals that died, were disposed of, or went missing. All count as no longer in care.

## Why the newer files are left out

Austin changed software on 2025-05-05. The newer files ({new_intakes} intakes, {new_outcomes} outcomes) run from {new_first} to {new_last} in this download and are still being updated, so these numbers change with each download. They do not join cleanly:

- **Animals got new ID numbers.** {new_shared_ids} IDs appear in both systems, so a returning animal cannot be recognised.
- **Animals in care during the switch cannot be followed by ID.** The new outcomes include {carried} animals that arrived before the switch, and {carried_no_time} of those arrival dates have lost their time of day. The old files show {waiting} intakes with no outcome, a similar number. Matching by name and arrival date links {linked} of them. That is useful as a check but too loose to build on, because many animals have no name.
- **The two systems overlap slightly.** {new_overlap} new intakes are dated before the old files end, so some arrivals may be in both.
- **The columns mean different things.** Intake types, outcome types and species lists were all replaced. For example, "Kitten" and "Puppy" are now species, and dead-on-arrival animals have their own outcome. How they line up is an [open question](start-here.md#open-questions).
- **The city's site lists no license for the newer files.** The older ones are marked public domain. Check this before relying on them.
