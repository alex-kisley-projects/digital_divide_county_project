"""Run the project pipeline end to end (course 6.2: Phases 1-6), in order, and stop at the first failure.

Runs the project notebooks in scripts/ from the Ookla aggregation (03a) to the report (12). Each
notebook runs in a fresh kernel with its own folder as the working directory, exactly like
Restart Kernel -> Run All. The cleaning notebooks (02a-02g) and the downloads (01) are not part of the
run: they work on the raw files once and their outputs (processed_data/cleaned/) are inputs here.

Step 04b (scripts/04_merge/build_geometry.py, a plain script) makes the county map file
processed_data/final/county_digital_divide_geo.parquet from the public TIGER county zip and the tracked
final dataset. That file is too big for git, so on a fresh clone 04b builds it (downloading the zip if
needed, no API key); when step 04 has just written it, 04b sees it is up to date and does nothing.

The data dictionary (05b) runs twice: after 06a, and again after 11 (as 05b-final) so that it also
documents the county clusters (07) and the composite index in county_scores.parquet (11).

Usage (from the project root, with the project's virtual environment active):
    python scripts/run_analysis.py --list                    # show the plan and which files exist; run nothing
    python scripts/run_analysis.py --skip-data --in-place    # fastest full re-run: 04b, then 06a to 12
    python scripts/run_analysis.py --in-place                # everything, 03a to 12 (needs the raw data)
    python scripts/run_analysis.py --from 08 --in-place      # resume from a step
    python scripts/run_analysis.py --only 10 11 --in-place   # run only these steps

--in-place saves the executed notebooks over the ones in scripts/. Use it for a full run: step 12 takes
some key numbers from the saved outputs of the 08-11 notebooks in scripts/. Without it, the executed
copy of each notebook goes to outputs/executed_notebooks/, so a failed run never overwrites a good
notebook in scripts/. One JSON line per step is appended to outputs/run_analysis_log.jsonl.
Exit code 0 = every step ran; 1 = a step failed, or no step matched the options.
"""
import argparse
import json
import re
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbclient.exceptions import CellExecutionError, CellTimeoutError, DeadKernelError

ROOT = Path(__file__).resolve().parents[1]

# (step, notebook or script, course phase, slow data-preparation step?) in pipeline order
STEPS = [
    ("03a", "scripts/03_aggregate/03a_aggregate_ookla.ipynb", "preprocessing: Ookla tiles -> counties", True),
    ("04", "scripts/04_merge/04_merge.ipynb", "preprocessing: merge and derived variables", True),
    ("04b", "scripts/04_merge/build_geometry.py", "county map file (built only if missing or out of date)", False),
    ("05a", "scripts/05_qa/05a_quality_report.ipynb", "preprocessing: quality report", True),
    ("06a", "scripts/06_eda/06a_setup_and_profile.ipynb", "Phase 0-1: setup, profile, missingness", False),
    ("05b", "scripts/05_qa/05b_data_dictionary.ipynb", "data dictionary", False),
    ("06b", "scripts/06_eda/06b_spatial_clusters.ipynb", "Phase 1.2: Moran's I, LISA", False),
    ("07", "scripts/07_clusters/07_cluster_counties.ipynb", "Phase 2: county clusters", False),
    ("08", "scripts/08_models/08_spatial_cv_models.ipynb", "Phase 3: spatial-CV models", False),
    ("09", "scripts/09_explain/09_shap_explain.ipynb", "Phase 4: SHAP", False),
    ("10", "scripts/10_robustness/10_sensitivity.ipynb", "Phase 5: robustness and sensitivity", False),
    ("11", "scripts/11_policy/11_priority_and_report.ipynb", "Phase 6: composite index, priority matrix, reports", False),
    ("05b-final", "scripts/05_qa/05b_data_dictionary.ipynb", "data dictionary again, with clusters (07) and scores (11)", False),
    ("12", "scripts/12_report/12_report_figures.ipynb", "report figures and the technical report", False),
]
NAMES = [s for s, *_ in STEPS]
OPTIONAL = {"12"}                                # included in a full run only when its notebook exists
READS_SAVED_OUTPUTS = {"08", "09", "10", "11"}   # step 12 reads key numbers from these notebooks as saved in scripts/


def run_script(path, timeout):
    """Run a plain Python step with this interpreter, from the project root. Returns the error message ("" = ok)."""
    try:
        done = subprocess.run([sys.executable, str(path)], cwd=ROOT, timeout=timeout)
    except subprocess.TimeoutExpired:
        return f"timed out after {timeout} s"
    return "" if done.returncode == 0 else f"exit code {done.returncode}"


def run_notebook(path, timeout, in_place):
    """Execute one notebook top to bottom and save it. Returns (error message, saved-to path); "" = ok."""
    nb = nbformat.read(path, as_version=4)
    client = NotebookClient(nb, timeout=timeout, kernel_name="python3", resources={"metadata": {"path": str(path.parent)}})
    error = ""
    try:
        client.execute()
    except (CellExecutionError, CellTimeoutError, DeadKernelError) as err:      # a cell error, a timeout or a crashed kernel
        text = re.sub(r"\x1b\[[0-9;]*m", "", str(err)).strip()        # drop terminal colour codes
        error = text.splitlines()[-1][:300] if text else type(err).__name__
        print(str(err)[-3000:], file=sys.stderr)
    finally:
        if in_place and not error:
            target = path
        else:                                            # also a failed --in-place run: the notebook in scripts/ stays as it was
            target = ROOT / "outputs" / "executed_notebooks" / path.name
            target.parent.mkdir(parents=True, exist_ok=True)
        nbformat.write(nb, target)                       # a failed run is saved too, with outputs up to the error
    return error, str(target.relative_to(ROOT)).replace("\\", "/")


def run_step(step, rel_path, timeout, in_place):
    """Run one step (notebook or script). Returns (ok, seconds, error message); any exception counts as a failure."""
    path = ROOT / rel_path
    started, error, saved_to = time.time(), "", ""
    try:
        if path.suffix == ".py":
            error = run_script(path, timeout)
        else:
            error, saved_to = run_notebook(path, timeout, in_place)
    except Exception as err:                              # unreadable notebook, missing kernel, locked file, ...
        error = (f"{type(err).__name__}: {err}".splitlines() or [type(err).__name__])[0][:300]
        print(f"[{step}] {rel_path}: {error}", file=sys.stderr)
    seconds = round(time.time() - started, 1)
    record = {"timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"), "step": step, "notebook": rel_path,
              "seconds": seconds, "status": "failed" if error else "ok", "error": error, "saved_to": saved_to}
    with open(ROOT / "outputs" / "run_analysis_log.jsonl", "a", encoding="utf-8") as fh:
        fh.write(json.dumps(record) + "\n")
    print(f"[{step}] {rel_path}: {record['status']} in {seconds} s", flush=True)
    return not error, seconds, error


def build_plan(args):
    plan = [s for s in STEPS if not (args.skip_data and s[3])]
    # an optional step joins a full run only when its notebook exists; naming it in --only always includes it
    plan = [s for s in plan if s[0] not in OPTIONAL or (ROOT / s[1]).exists() or (args.only and s[0] in args.only)]
    if args.only:
        plan = [s for s in plan if s[0] in args.only]
    if args.start:
        plan = [s for s in plan if NAMES.index(s[0]) >= NAMES.index(args.start)]
    return plan


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--list", action="store_true", help="print the plan and exit (dry run)")
    ap.add_argument("--skip-data", action="store_true", help="skip the slow data-preparation steps 03a, 04, 05a (they need the raw data)")
    ap.add_argument("--from", dest="start", choices=NAMES, help="first step to run, e.g. 08")
    ap.add_argument("--only", nargs="+", choices=NAMES, help="run only these steps (kept in pipeline order)")
    ap.add_argument("--timeout", type=int, default=7200, help="seconds allowed per cell, or per script step (default 7200)")
    ap.add_argument("--in-place", action="store_true", help="save executed notebooks over the ones in scripts/ (use for a full run)")
    args = ap.parse_args(argv)

    plan = build_plan(args)
    missing = [p for _, p, _, _ in plan if not (ROOT / p).exists()]
    if args.list or not plan:
        print(f"Plan: {len(plan)} of {len(STEPS)} steps" + (" (data steps skipped)" if args.skip_data else ""))
        for step, p, phase, slow in plan:
            print(f"  {step:9s} {p:55s} {'(missing)' if p in missing else 'ok':10s} {phase}{' [slow data step]' if slow else ''}")
        if not plan:
            print("No step matches these options (for example, --only names a data step that --skip-data removes).", file=sys.stderr)
            return 0 if args.list else 1
        return 0
    if missing:
        print("Cannot start: these files are missing: " + ", ".join(missing), file=sys.stderr)
        return 1
    if not (ROOT / "requirements.txt").exists():
        print("Cannot start: requirements.txt is missing from the project root. It pins the package versions the notebooks are checked against "
              "(step 11 asserts them); restore it from git before running.", file=sys.stderr)
        return 1
    names = {s for s, *_ in plan}
    if "12" in names and names & READS_SAVED_OUTPUTS and not args.in_place:
        print("Note: step 12 reads key numbers from the 08-11 notebooks saved in scripts/. Without --in-place it uses "
              "the outputs saved there before this run.", file=sys.stderr)

    (ROOT / "outputs").mkdir(exist_ok=True)
    results, t0 = [], time.time()
    for step, p, _, _ in plan:
        ok, seconds, error = run_step(step, p, args.timeout, args.in_place)
        results.append((step, "ok" if ok else "FAILED", seconds, error))
        if not ok:
            break
    print("\nSummary")
    for step, status, seconds, error in results:
        print(f"  {step:9s} {status:7s} {seconds:8.1f} s  {error}")
    not_run = [s for s, *_ in plan][len(results):]
    if not_run:
        print("  not run (stopped at the first failure):", ", ".join(not_run))
    print(f"Total {time.time() - t0:.0f} s")
    if results[-1][1] != "ok":
        print(f"Stopped: step {results[-1][0]} failed. Fix it, then rerun with --from {results[-1][0]}", file=sys.stderr)
        return 1
    print("All steps finished.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
