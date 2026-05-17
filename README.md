# ColabX

Run local Python scripts in your own Google Colab runtime from the terminal.

ColabX is an experimental, local-only automation tool. It opens or reuses your own
browser profile, creates a managed Colab notebook behind the scenes, injects a
small runner cell, and streams visible notebook output back to your terminal.

```bash
pip install -e .
python -m playwright install chromium

colabx login
colabx run examples/hello_gpu.py --gpu --show
```

## What It Is

- A CLI wrapper around your personal Colab workflow
- Local browser automation using a persistent profile on your machine
- A way to run `python train.py` without manually copy-pasting notebook cells
- Visible and auditable notebook execution when launched with `--show`

## What It Is Not

- Not an official Google or Colab API
- Not a GPU provider
- Not a way to bypass Colab limits, quotas, captchas, or UI confirmations
- Not SSH, remote desktop, proxying, account sharing, or multi-account rotation
- Not suitable for production jobs

GPU availability, runtime lifetime, disconnects, and accelerator choices are
controlled by Google Colab. ColabX requests a GPU workflow and verifies the
runtime with `nvidia-smi`, but it cannot guarantee that a GPU will be assigned.

## Commands

```bash
colabx login
colabx run script.py --gpu
colabx run script.py --show
colabx run script.py --dry-run
colabx status
colabx doctor
```

## How It Works

1. `colabx login` opens a local Chromium profile.
2. You sign in to Google in that browser. Credentials stay local.
3. `colabx run script.py` opens Colab with the same local browser profile.
4. ColabX creates a code cell that writes your script into `/content/colabx`
   and runs it with Python.
5. Output visible in the notebook is mirrored back to the terminal when possible.

The notebook layer still exists because consumer Colab is notebook-based. ColabX
manages it so the terminal can be your primary interface.

## Safety Model

ColabX does not run a hosted credential service. It does not ask for your Google
password, does not store Google cookies on a server, and does not share access to
your account. The persistent browser profile lives under your local user data
directory and can be deleted at any time with `colabx logout`.

Headless execution is intentionally marked experimental:

```bash
colabx run train.py --headless
```

If Colab asks for confirmation, reconnects, account selection, or runtime
changes, rerun with `--show` so the browser is visible.

## Development

```bash
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"
python -m playwright install chromium
pytest
ruff check .
```

See [docs/architecture.md](docs/architecture.md) for the local-only execution
model and [ROADMAP.md](ROADMAP.md) for planned backends and non-goals.

## Status

This is an alpha MVP. The stable core is the CLI, runner-cell generation, local
profile handling, and dry-run flow. Browser automation against Colab may need
selector updates as Colab changes.
