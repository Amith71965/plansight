# Owner workflow

The public origin is [Amith71965/plansight](https://github.com/Amith71965/plansight). Keep this a standalone repository in the default terminal home directory, `~/plansight`. GitHub CLI authenticates as `Amith71965`. Git uses the same account's numeric no-reply address locally. A cloud terminal and a Mac have separate homes, keychains and virtual environments.

## First checkout on the owner's Mac

Run from Terminal with Git, GitHub CLI, Make and Python 3.10+ installed. If a checkout already exists, inspect its remote and status first. Never replace an existing directory.

```bash
cd ~
gh auth status || gh auth login --hostname github.com --git-protocol https --web
gh repo clone Amith71965/plansight ~/plansight
cd ~/plansight
bash scripts/local-setup.sh
source .venv/bin/activate
make demo
```

The bootstrap checks the signed-in account and numeric ID, sets local Git identity, audits the current branch, creates the virtual environment, runs all checks and lists local tools. Use `make setup PYTHON=python3.12` when selecting another installed interpreter. Activate in every new shell. Make targets explicitly call the project interpreter.

Use `.venv/bin/python -m pip` or `uv pip install --python .venv/bin/python` for future Python packages. Keep caches under `.cache/`, Node dependencies under the relevant project directory and model assets under `artifacts/`. Add dependencies when a test needs them. Pin and commit lockfiles per runtime. Do not install globally, commit environments, or send credentials through chat. The geometry and dataset commands require only the Python standard library.

## One phase at a time

1. Start from a clean and updated default branch. Make a short issue naming the behavior, first failing test, measurable acceptance gate, resource budget and capture. One coherent task can have several commits.
2. Write a regression test. Run it and confirm it fails for the intended reason. Record the observed failure in the PR notes. Implement the smallest fix and rerun the focused test. Refactor with green tests. Keep test and implementation in the same passing commit unless a separate test fixture stands on its own.
3. Check the full suite, inspect the staged patch and commit each meaningful unit immediately. Use short one-line subjects and PR descriptions up to 50 words. Keep actual experiment records in versioned Markdown or JSON. Do not add automated co-authorship trailers.
4. Run the identity audit before each push. Push the branch as work progresses. Open one draft PR once the first task commits are ready, then push updates to that same branch. Keep GitHub Actions read-only. No bot commits, automatic merges or history rewrites.
5. Before review, inspect generated diagrams, correct the README, save a clip and verify its provenance. Reproduce the gate from a clean checkout. Record exact test counts, failures, limitations, runtime and links. Mark ready only after addressing blockers. Review new behavior and negative cases before merging.
6. After approval, fast-forward locally when the base is an ancestor and branch rules permit it. If the base changed, integrate it on the topic branch using an owner-authored merge, verify again and obtain review. Preserve individual commits and check the PR closed as merged. Never force-push. Use a reviewed revert commit if a release regresses.

### Example for Phase 1

The branch and [PR #3](https://github.com/Amith71965/plansight/pull/3) already exist. For review, use `gh pr checkout 3`, `make verify` and `make pilot`. The sequence below illustrates how to start a new phase with its own branch and issue.

```bash
git switch main
git pull --ff-only origin main
git switch -c phase/01-data
gh issue create --title "Keep project families in one split" \
  --body "Reject shared parent IDs and unauthorized assets. Include a manifest fixture and a repeatable split audit."
# Write the failing test, run it, implement and repeat.
.venv/bin/python -m unittest discover -s tests -p 'test_manifest.py' -v
make verify
git add -p
git diff --cached --check
git diff --cached
git commit -m "Reject projects shared across data splits"
make publish
gh pr create --draft --base main --head phase/01-data \
  --title "Validate drawing provenance and splits" \
  --body "Add manifest and split checks. Record the failing fixture, final test count and data-card link before review."
```

Stage new files explicitly before using `git add -p`. Run `make publish` again for subsequent commits. It checks the origin, account, visibility, author and committer history, co-author trailers, tests, clean worktree and remote hash. It pins one commit and one push URL for verification, publishing and readback. It pushes only the current task branch. Use `gh pr ready` and `gh pr checks` at the review boundary. Review the contributor listing after merge with `gh api repos/Amith71965/plansight/contributors --jq '.[].login'`. A public repository can receive outside proposals. Inspect any proposed history before accepting it.

## Checks by cost

- Each commit runs local unit tests, diagram consistency checks and whitespace checks. CI checks the actual submitted history and repeats the offline suite with Python 3.10 and 3.12. Use test doubles for external services and temporary directories for writes.
- Each model change adds fixture-level checks for transforms, scoring, package compatibility and checkpoint loading. Run heavier GPU experiments separately on authorized data, attach the run manifest, then compare on the frozen validation set.
- A release candidate receives the locked evaluation, interruption and rollback drills, browser review, fresh-clone verification and a video inspection. Keep failed runs in the report. Never quietly relax a gate after seeing the result.
- Before any public push, check samples, logs, screenshot corners, document metadata and chart labels for private information. Exclude raw scans, raw footage, credentials and private customer data. Publish only reviewed assets.
