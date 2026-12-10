import ctypes
from ctypes import wintypes
import os
import subprocess
import sys
import time
from pathlib import Path

import pytesseract
from PIL import ImageGrab
from pytesseract import Output
from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.support.ui import WebDriverWait

TOR_BROWSER = Path(r"C:\Users\user\Desktop\Tor Browser\Browser")
TOR_EXE = TOR_BROWSER / "firefox.exe"
TOR_PROFILE = TOR_BROWSER / "TorBrowser" / "Data" / "Browser" / "profile.default"
TESSERACT_EXE = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
CHECK_URL = "https://check.torproject.org/"
MANUAL_PROMPT = (
    "Manual assistance required. Please connect Tor Browser and press Enter to continue."
)

user32 = ctypes.windll.user32
user32.GetForegroundWindow.restype = wintypes.HWND
user32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
user32.GetWindowThreadProcessId.restype = wintypes.DWORD
user32.GetWindowRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
user32.GetWindowRect.restype = wintypes.BOOL
user32.SetCursorPos.argtypes = [ctypes.c_int, ctypes.c_int]
user32.SetCursorPos.restype = wintypes.BOOL


def foreground_browser_window(browser_pid):
    window = user32.GetForegroundWindow()
    process_id = wintypes.DWORD()
    user32.GetWindowThreadProcessId(window, ctypes.byref(process_id))
    return window if window and process_id.value == browser_pid else 0


def locate_connect_button(window):
    rectangle = wintypes.RECT()
    if not user32.GetWindowRect(window, ctypes.byref(rectangle)):
        return None

    bounds = (rectangle.left, rectangle.top, rectangle.right, rectangle.bottom)
    screenshot = ImageGrab.grab(bbox=bounds)
    words = pytesseract.image_to_data(screenshot, output_type=Output.DICT)
    matches = []

    for index, word in enumerate(words["text"]):
        if word.strip().casefold() != "connect":
            continue
        try:
            confidence = float(words["conf"][index])
        except ValueError:
            continue
        if confidence >= 85:
            x = int(words["left"][index]) + int(words["width"][index]) // 2
            y = int(words["top"][index]) + int(words["height"][index]) // 2
            matches.append((rectangle.left + x, rectangle.top + y))

    return matches[0] if len(matches) == 1 else None


def click_connect_if_safe(browser_pid):
    window = foreground_browser_window(browser_pid)
    if not window:
        print("Tor Browser is not the foreground window; no click was sent.")
        return False

    point = locate_connect_button(window)
    if not point:
        print("OCR did not find one unambiguous Connect button with high confidence.")
        return False

    if foreground_browser_window(browser_pid) != window:
        print("Foreground window changed before click; no click was sent.")
        return False

    if not user32.SetCursorPos(*point):
        print("Could not move the pointer to the Connect button; no click was sent.")
        return False
    if foreground_browser_window(browser_pid) != window:
        print("Foreground window changed before click; no click was sent.")
        return False
    user32.mouse_event(0x0002, 0, 0, 0, 0)
    user32.mouse_event(0x0004, 0, 0, 0, 0)
    print("Clicked the OCR-identified Connect button in the foreground Tor Browser.")
    return True


def announce_manual_help():
    print(MANUAL_PROMPT, flush=True)
    powershell = (
        "Add-Type -AssemblyName System.Speech; "
        "$voice = New-Object System.Speech.Synthesis.SpeechSynthesizer; "
        "$voice.Speak('Manual assistance required. Please connect Tor Browser and press Enter to continue.')"
    )
    try:
        subprocess.run(
            ["powershell.exe", "-NoProfile", "-Command", powershell],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError) as error:
        print(f"Offline voice announcement unavailable: {error}")


def wait_for_manual_connection():
    announce_manual_help()
    input("Press Enter after connecting Tor Browser: ")


def verify_tor(driver):
    print("Checking Tor connection at check.torproject.org...")
    try:
        driver.get(CHECK_URL)
        WebDriverWait(driver, 45).until(
            lambda browser: "congratulations" in browser.find_element("tag name", "body")
            .text.casefold()
        )
        print("Tor connection verified successfully.")
        return True
    except Exception as error:
        print(f"Tor verification did not pass: {error}")
        return False


def connect_and_verify(driver, browser_pid):
    click_attempted = False
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        if click_connect_if_safe(browser_pid):
            click_attempted = True
            break
        time.sleep(2)

    if not click_attempted:
        wait_for_manual_connection()

    while True:
        if verify_tor(driver):
            return
        wait_for_manual_connection()


def main():
    if not TOR_EXE.is_file():
        sys.exit(f"Tor Browser executable not found: {TOR_EXE}")
    if not TOR_PROFILE.is_dir():
        sys.exit(f"Tor Browser profile not found: {TOR_PROFILE}")
    if not TESSERACT_EXE.is_file():
        sys.exit(f"Tesseract executable not found: {TESSERACT_EXE}")

    pytesseract.pytesseract.tesseract_cmd = str(TESSERACT_EXE)
    os.environ["TESSDATA_PREFIX"] = str(TESSERACT_EXE.parent / "tessdata")

    options = Options()
    options.binary_location = str(TOR_EXE)
    options.add_argument("-profile")
    options.add_argument(str(TOR_PROFILE))

    driver = None
    keep_open = False
    try:
        print("Starting the installed Tor Browser with Selenium...")
        driver = webdriver.Firefox(options=options)
        browser_pid = int(driver.capabilities["moz:processID"])
        print(f"Tor Browser started with process ID {browser_pid}.")
        print("Waiting for the Tor connection screen. No internal page is opened by WebDriver.")

        connect_and_verify(driver, browser_pid)
        keep_open = True
        print("Browser is ready and remains open for Selenium control.")
        while driver.window_handles:
            time.sleep(2)
    except KeyboardInterrupt:
        print("Stopping browser on user request.")
    except Exception as error:
        print(f"Error: {error}")
    finally:
        if driver and not keep_open:
            driver.quit()


if __name__ == "__main__":
    main()
