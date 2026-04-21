  ---
  Demo day (March 27) run order

  # Terminal 1 — train (only needed once)
  bash scripts/train.sh

  # Terminal 2 — start API
  bash scripts/api.sh

  # Terminal 3 — launch UI
  bash scripts/ui.sh

  Or everything in one command:
  bash scripts/super_run.sh           # with training
  bash scripts/super_run.sh --skip_train  # skip if already trained