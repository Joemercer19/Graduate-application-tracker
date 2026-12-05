# GradTrack

I wanted one place to see which graduate roles I’ve applied for and which ones
need my attention. GradTrack is a small Python command-line tool that keeps
that information in a CSV instead of a database.

## What it tracks

Each row has three fields: **date applied**, **role** and **stage**. I put the
employer name in the role field so I can tell similar graduate roles apart.

| Stage | What it means |
| --- | --- |
| `applied` | My application was submitted. |
| `awaiting response` | It’s under review, or I’ve completed the latest step. |
| `action to be taken` | I need to do something, like complete an assessment or attend an interview. |
| `rejected` | The employer confirmed I’m no longer being considered. |

Dates use `YYYY-MM-DD`. If I import an older application and can’t verify the
submission date, I leave it blank rather than guessing.

## Try it

You’ll need Python 3.10 or newer. There are no extra packages to install. Run
these commands from the project folder:

```sh
# List the fictional applications included in the repo
python3 gradtrack.py --file examples/applications.csv list

# Create or update a separate tracker in applications.csv
python3 gradtrack.py add 2026-12-01 "Example Studio — Graduate Developer" applied
python3 gradtrack.py set-stage 2026-12-01 "Example Studio — Graduate Developer" "awaiting response"
python3 gradtrack.py list
```

For a row with an unverified date, pass `""` as the date when using
`set-stage`. The sample CSV is fictional. My real tracker is kept separate
and should not be added to a public repo.

## What I practised

I wanted to build on the Python I’ve used in my computer vision coursework and
Risk AI dissertation. Here the focus is on reading and writing files, checking
input and making the tool usable from the terminal. I’ve left notes in the
source on things I want to refer back to, like how `DictReader` turns CSV rows
into dictionaries and why the script writes to a temporary file before
replacing the tracker.

To run the tests:

```sh
python3 -m unittest discover -s tests -v
```

The tests cover adding and updating a record, invalid dates and stages,
duplicates, unchanged updates, and imported records with no verified date.

## What’s separate

The Python script doesn’t sign into email accounts or push to GitHub. The
scheduled inbox check is separate from the code, so the project can run without
mailbox credentials.
