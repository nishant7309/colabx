# Roadmap

ColabX starts as a personal automation CLI. The goal is a clean terminal UX while
keeping account auth local and notebook execution auditable.

## MVP

- Local persistent browser profile
- `colabx login`
- `colabx run script.py --dry-run`
- Managed notebook runner cell
- Script arguments and environment variables
- Dependency checks with `colabx doctor`

## Next

- More reliable visible-mode notebook selector handling
- Project folder sync through Drive or a temporary archive cell
- Runtime status detection
- Better terminal output streaming from Colab cells
- Optional backend abstraction for SSH, Kaggle, RunPod, or Colab Enterprise

## Non-Goals

- Hosted Google credential storage
- Account sharing or pooled accounts
- SSH, remote desktop, proxying, or background multi-account quota rotation
- Promising a specific GPU type on consumer Colab
