# Problem A — The Reconciler

Needs only Linux + Python 3.8+ (standard library only; no pip, no internet).

One command (from this folder):

    ./run.sh

reads `data/register_a.csv` and `data/register_b.csv`, writes `matches.csv` (~30 s, one core).

On other files:

    ./run.sh /path/register_a.csv /path/register_b.csv /path/matches.csv

Optional checks:

    python3 check_format.py matches.csv
    python3 evaluate.py            # F1 against data/sample_key.csv

Layout: `run.sh` entry point · `src/recon.py` (cleaning, candidates, features) · `src/match.py` (scoring, output) ·
`src/model.json` (logistic-regression weights fitted on sample_key.csv) · `claims.json` (expected score).
