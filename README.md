# School-Matching Experiment (oTree)

Code for a laboratory experiment on how people report preferences to school-matching systems when they cannot always rank every option. Participants state pairwise comparisons, including a **"cannot compare"** option, and are then assigned to schools by one of two standard mechanisms. The experiment tests how reporting behavior and  mechanisms affect assignment outcomes.

This repository contains the experiment software only. No participant data is included. The analysis code is in [DataAnalysisMatching.py](https://github.com/Siru645/DataAnalysisMatching.py).

## Design in brief

- **Setting:** groups of 3 participants are matched to 3 schools (X, Y, Z), each with capacity 1. School payoffs are lotteries (for example, "4 balls pay $18, 6 balls pay $8", a sure $15, or an ambiguous mix), so participants may be genuinely unable to rank some options.
- **Mechanisms (between-subject treatments):**
  - Deferred Acceptance (`DA_Pairwise`)
  - Top Trading Cycles (`TTC_Pairwise`)
- **Preference reporting:** pairwise comparisons that allow "cannot compare" in addition to a strict choice, which lets participants report incomplete preferences.
- **Structure of a session:**
  1. `instruction`: consent, instructions, comprehension check
  2. `practice_p1`: practice rounds
  3. `preference`: two rounds of preference elicitation (Part 1)
  4. `mechanisms_p`: 20 matching rounds in rotating groups of 3 (Part 2)
  5. `survey_payment`: post-task survey and payment calculation
- The `new_*` apps are the revised version with different school lotteries of the same flow (updated instructions and lottery displays). Session configs for both versions are in `settings.py`.

## Repository layout

```
settings.py            session configs, rooms, oTree settings
instruction/           welcome, consent, instructions, comprehension check
practice_p1/           practice for Part 1
preference/            Part 1: preference elicitation (tables.py holds the lottery tables)
mechanisms/            DA and TTC implementations (preferences submitted as lists)
mechanisms_p/          Part 2 matching rounds, pairwise version
survey_payment/        survey and payment
new_*/                 revised versions of the apps above
_static/               images and CSS
_rooms/                lab participant labels
```

The matching algorithms are in `mechanisms/DAMechanism.py` and `mechanisms/TTCMechanism.py` (and the `new_mechanisms` copies).

## Running it

Requires Python 3.9+ and oTree 5.

```bash
pip install -r requirements.txt
otree devserver
```

Open http://localhost:8000 and choose a session (for example `DA_Pairwise`). Each config defaults to 12 demo participants. For a real session, set the participant count to a multiple of 3.

For production, set the admin password in the environment before starting the server:

```bash
export OTREE_ADMIN_PASSWORD=<your password>
export OTREE_PRODUCTION=1
```

## Notes

- The experiment was run in the lab in Spring 2025 with 264 participants. Data are not distributed with this repository.
- This is research code written for a single study. Some apps duplicate each other between the original and `new_*` versions.
