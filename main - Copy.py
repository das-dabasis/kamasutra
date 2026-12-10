from pathlib import Path
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
import sys

# Tor Browser installation path
TOR_BROWSER = Path(
    r"C:\Users\user\Desktop\Tor Browser\Browser"
)

TOR_EXE = TOR_BROWSER / "firefox.exe"
TOR_PROFILE = (
    TOR_BROWSER / "TorBrowser" / "Data" / "Browser" / "profile.default"
)

if not TOR_EXE.is_file():
    sys.exit("Tor Browser executable not found.")

if not TOR_PROFILE.is_dir():
    sys.exit("Tor Browser profile not found.")

options = Options()
options.binary_location = str(TOR_EXE)

options.add_argument("-profile")
options.add_argument(str(TOR_PROFILE))

driver = None

try:
    print("Starting Tor Browser...")

    driver = webdriver.Firefox(options=options)

    print("Tor Browser started.")
    print("Connect to Tor if prompted.")

    input("Press Enter after Tor connects...")

    driver.get("https://check.torproject.org/")

    input("Press Enter to close the browser...")

except Exception as error:
    print(f"Error: {error}")

finally:
    if driver:
        driver.quit()