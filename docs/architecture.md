# Architecture

ColabX is intentionally local-first.

```text
local terminal
  -> colabx CLI
  -> Playwright persistent browser profile
  -> user's own Colab session
  -> managed notebook runner cell
  -> terminal output mirror
```

## Auth

`colabx login` opens a browser profile on the user's machine. Google credentials
are handled by the browser and are not sent to a ColabX server. Deleting the local
profile removes ColabX's stored browser session.

## Execution

For a small script, ColabX base64-encodes the file into a generated notebook cell.
That cell writes the script to `/content/colabx`, runs it with Python, and prints a
sentinel exit-code line. The CLI watches visible output areas and returns the exit
code when it sees the sentinel.

## GPU Handling

`--gpu` does not allocate a GPU by itself. It verifies that the current Colab
runtime has `nvidia-smi` available before running the script. If Colab requires a
runtime selection prompt, the user should run with `--show` and select a GPU
runtime in the visible UI.

## Failure Mode

If Colab changes its UI, asks for sign-in, or shows a confirmation prompt, ColabX
should fail with an instruction to rerun with `--show`. Silent credential handling
or hosted account automation is outside the project scope.
