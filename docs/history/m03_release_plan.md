# M03 — Manual publication plan

Technical GO with scientific reservations, 4/4 tasks. Await user milestone validation before publication. M03-03 was approved; M03-04 completes inference with no retraining or test optimization. No agent Git mutation performed. Branch inspected: `master`; origin: `https://github.com/LaassriaAbdellah/AquaMind_AI.git`. Last confirmed publication remains M02, `416205d1591922aed7cddb0f48636a515ec7e139`.

## Files and content

The exact additive pathspec is `docs/m03_commit_files.txt`. Includes all M03 uncommitted changes, not just M03-04:

- AGENTS, README, ROADMAP, PROGRESS and interview preparation; data contracts and M03 technical checks/model card.
- Frozen selection, dataset manifest, test result and release evidence; training/evaluation configuration and small frozen model parameters.
- Supervised feature builder, selection, final evaluation and inference modules; targeted tests and guarded release verifier.
- This plan, the explicit file list and English commit message.

The list contains **32 paths**. Read-only prepublication checks passed: tracked whitespace diff, four expected generated/input/environment exclusions, targeted newline attributes and a credential-pattern scan of all listed files (zero matches). The scan is a bounded check, not a proof that every possible secret format is detectable.

Local data, forecasts, raw inputs, generated HTML/reports, runtime model copy, environments and reference PDFs remain excluded. The small JSON contains model statistics/parameters, no observation series or credentials. Preserve local artifacts separately under existing provenance/redistribution rules. Do not stage ignored files or force-add data.

## Commands after milestone validation

Run from the repository root in PowerShell. Review the staged content before commit:

```powershell
git add --pathspec-from-file=docs/m03_commit_files.txt
git diff --cached --stat
git diff --cached --check
git diff --cached
git commit -F docs/m03_commit_message.txt
git push origin master
git rev-parse HEAD
git status --short
```

No force push. If another remote commit appeared, stop and inspect the divergence before choosing integration commands. This plan does not claim a remote check or a successful publication. After success, provide the commit hash and confirmation of both commit and push; only then record publication in PROGRESS. That later progress update is a normal uncommitted documentation change until a subsequent manual commit. M04 requires separate explicit authorization.
