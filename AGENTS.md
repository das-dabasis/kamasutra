# Agent instructions

## Project

This is a Windows Python script that launches an installed Tor Browser through
Selenium, uses OCR to locate its Connect button, and verifies the connection at
https://check.torproject.org/.

- `main.py` is the current entry point.
- `main - Copy.py` is an older standalone variant. Preserve it unless the task
  specifically calls for changing it.
- `requirements.txt` lists Selenium, pytesseract, and Pillow dependencies.
- `venv/` and `__pycache__/` are local generated directories; do not edit them.

## Setup and execution

Use PowerShell from the project root. With the existing virtual environment:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe main.py
```

The application requires an interactive Windows desktop, Tor Browser, and
Tesseract OCR. Installation paths are defined by `TOR_BROWSER` and
`TESSERACT_EXE` in `main.py`; check them against the local machine before running.
Selenium also needs a compatible Firefox driver, normally resolved through
Selenium Manager.

Running the application launches a browser, may move the pointer and click,
accesses the network, and can wait for manual input. Use an attended session for
end-to-end verification.

## Editing guidelines

- Preserve existing user changes, including untracked files.
- Keep changes focused on the requested task and follow the existing Python
  style: four-space indentation, snake_case functions, and uppercase constants.
- Preserve the foreground process checks, OCR confidence threshold, unique
  button match requirement, and manual connection fallback when changing UI
  automation.
- Keep Tor verification and manual retry behavior explicit; do not report a
  connection as verified unless the verification succeeds.
- Avoid introducing additional dependencies unless the change requires them;
  record any new dependency in `requirements.txt`.

## Validation

There is currently no automated test suite or configured linter. For Python
changes, perform a syntax check without launching the application:

```powershell
.\venv\Scripts\python.exe -c "import ast; from pathlib import Path; ast.parse(Path('main.py').read_text(encoding='utf-8')); print('Syntax OK')"
```

Include other changed Python files in syntax checks as applicable. For changes
to connection behavior, use an attended Windows session to check successful
verification and the manual fallback when practical. Report any checks that
could not be run and why. Documentation-only changes need a content and diff
review, not a browser launch.

Before finishing, inspect `git status --short`, review the diff (including newly
created files), and report files changed and validation results. Do not discard
unrelated changes or use destructive Git commands.
