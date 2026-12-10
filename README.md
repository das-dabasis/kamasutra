# KamaSutra

Double-click `run_browser.bat` to open the same browser interface used by Nandi.
The launcher uses the neighboring `Nandi` folder and its Python environment.
Both apps share the same saved links, labels, and summaries. Use **Research
links** to read and reopen saved entries, and **Collect page links** to add new
ones. Generate AI summaries in Nandi. Opening the window does not start Tor;
use **Open Tor** or **Go** when ready.

A Windows Python script that launches an installed Tor Browser with Selenium,
uses Tesseract OCR to locate its **Connect** button, and checks the connection at
https://check.torproject.org/.

## Requirements

- Windows with an interactive desktop.
- Python and a virtual environment.
- An installed Tor Browser and its browser profile.
- Tesseract OCR with English language data.
- Internet access. Selenium Manager normally resolves the compatible Firefox
  driver and may need to download it.

Python dependencies are listed in `requirements.txt`: Selenium, pytesseract, and
Pillow.

## Setup

Open PowerShell in the project directory. If there is no virtual environment,
create one:

```powershell
python -m venv venv
```

Install the dependencies:

```powershell
.\venv\Scripts\python.exe -m pip install -r requirements.txt
```

Check the constants near the top of `main.py` against your installation:

- `TOR_BROWSER`: the Tor Browser `Browser` directory containing `firefox.exe`.
- `TOR_PROFILE`: the browser profile directory, derived from `TOR_BROWSER`.
- `TESSERACT_EXE`: the path to `tesseract.exe`.

The script exits if the executable or profile paths are missing.

## Run

```powershell
.\venv\Scripts\python.exe main.py
```

Keep Tor Browser in the foreground during the connection attempt. The script
captures that window and clicks only when OCR finds exactly one `Connect` match
with confidence of at least 85. It checks the foreground process again before
clicking. This can move your pointer and click on the desktop.

If automatic clicking does not succeed within approximately 30 seconds, the
script prompts you to connect manually and press Enter. It also attempts an
offline Windows speech announcement.

The script then opens the Tor check page and waits up to 45 seconds for its body
text to contain `congratulations`. It reports verification only when this check
passes. If verification fails, it prompts for manual help and retries after you
press Enter.

After verification, the script stays running while browser windows remain open.
Close the browser windows to end the session.

## Project files

- `main.py`: current entry point.
- `main - Copy.py`: older standalone variant.
- `requirements.txt`: Python dependencies.
- `AGENTS.md`: project instructions for coding agents.

## Development and validation

There is currently no automated test suite or configured linter. Check Python
syntax without starting the browser:

```powershell
.\venv\Scripts\python.exe -c "import ast; from pathlib import Path; ast.parse(Path('main.py').read_text(encoding='utf-8')); print('Syntax OK')"
```

Check connection behavior in an attended Windows session, including successful
Tor verification and the manual fallback. Desktop interaction, installed paths,
OCR recognition, and Selenium compatibility require runtime verification on the
target machine.
