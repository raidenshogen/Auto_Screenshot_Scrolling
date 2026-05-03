# sreenscript.py
# 🎯 Purpose: Scroll Oracle Learn pages and capture screenshots automatically
# 🛠 Requirements: pip install selenium webdriver-manager

from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.core.os_manager import ChromeType  # ✅ Compatible with your version

import time
import os
import sys

# ================= 🔧 CONFIGURATION =================
URL = "https://mylearn.oracle.com/ou/ekit/118131/117252/e6dc3ea5-07f1-42d1-884d-a763b930f589/course"
SCREENSHOT_FOLDER = "screenshots"
TOTAL_PAGES = 368
DELAY_BETWEEN_PAGES = 2
DELAY_INITIAL_LOAD = 5

# Auto-detect Brave executable path (Windows)
BRAVE_PATHS = [
    r"C:\Program Files\BraveSoftware\Brave-Browser\Application\brave.exe",
    r"C:\Program Files (x86)\BraveSoftware\Brave-Browser\Application\brave.exe",
    os.path.expanduser(r"~\AppData\Local\BraveSoftware\Brave-Browser\Application\brave.exe"),
    os.path.expanduser(r"~\AppData\Roaming\BraveSoftware\Brave-Browser\Application\brave.exe"),
]

BRAVE_PATH = next((p for p in BRAVE_PATHS if os.path.exists(p)), None)
if not BRAVE_PATH:
    print("❌ ERROR: Brave browser not found!")
    sys.exit(1)

print(f"✅ Using Brave at: {BRAVE_PATH}")
os.makedirs(SCREENSHOT_FOLDER, exist_ok=True)

# Configure Brave options
options = Options()
options.binary_location =r"C:\\Users\\zenas\\AppData\\Local\\BraveSoftware\\Brave-Browser\\Application\\brave.exe"
options.add_argument("--headless=new")
options.add_argument("--window-size=1920,1080")
options.add_argument("--disable-gpu")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-blink-features=AutomationControlled")
options.add_experimental_option("excludeSwitches", ["enable-automation"])
options.add_experimental_option("useAutomationExtension", False)

driver = None

try:
    print("🚀 Initializing ChromeDriver for Brave...")

    # ✅ Explicitly get driver path and pass to Service
    driver_path = ChromeDriverManager(chrome_type=ChromeType.BRAVE).install()
    service = Service(driver_path)
    driver = webdriver.Chrome(service=service, options=options)

    driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
        "source": "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
    })

    print(f"🌐 Opening: {URL}")
    driver.get(URL)

    WebDriverWait(driver, 20).until(
        lambda d: d.execute_script("return document.readyState") == "complete"
    )
    time.sleep(DELAY_INITIAL_LOAD)

    print(f"📸 Starting capture of {TOTAL_PAGES} pages...")
    print(f"💾 Screenshots will be saved to: '{SCREENSHOT_FOLDER}/'")
    print("-" * 50)

    for i in range(TOTAL_PAGES):
        page_num = i + 1
        timestamp = time.strftime("%H:%M:%S")
        print(f"[{timestamp}] 📄 Page {page_num:03d}/{TOTAL_PAGES}", end=" ")

        screenshot_path = os.path.join(SCREENSHOT_FOLDER, f"page_{page_num:04d}.png")
        driver.save_screenshot(screenshot_path)
        print("✅ Saved")

        navigated = False

        try:
            next_btn = WebDriverWait(driver, 3).until(
                EC.element_to_be_clickable((By.XPATH, "//span[text()='Next']/.."))
            )
            driver.execute_script("arguments[0].click();", next_btn)
            navigated = True
            print("   ➡️  Next via XPath")
        except:
            pass

        if not navigated:
            selectors = [
                "button.next", ".next-btn", "[aria-label='Next']",
                ".pagination-next", "a.next", ".nav-next"
            ]
            for selector in selectors:
                try:
                    next_btn = driver.find_element(By.CSS_SELECTOR, selector)
                    driver.execute_script("arguments[0].click();", next_btn)
                    navigated = True
                    print(f"   ➡️  Next via CSS: {selector}")
                    break
                except:
                    continue

        if not navigated:
            try:
                body = driver.find_element(By.TAG_NAME, "body")
                body.send_keys(Keys.ARROW_RIGHT)
                time.sleep(0.5)
                body.send_keys(Keys.ENTER)
                print("   ⌨️  Next via keyboard")
                navigated = True
            except:
                print("   ⚠️  Could not navigate to next page")

        time.sleep(DELAY_BETWEEN_PAGES)

        page_text = driver.page_source.lower()
        if any(k in page_text for k in ["completed", "finish", "end of course", "congratulations"]):
            print("🏁 End of course detected — stopping early.")
            break

    print("-" * 50)
    print(f"🎉 SUCCESS! All screenshots saved in '{SCREENSHOT_FOLDER}/'")
    print(f"📁 Total files: {len(os.listdir(SCREENSHOT_FOLDER))}")

except KeyboardInterrupt:
    print("\n⚠️  Interrupted by user. Exiting...")
except Exception as e:
    print(f"\n❌ ERROR: {type(e).__name__}: {e}")
    if driver:
        try:
            debug_path = "error_debug.png"
            driver.save_screenshot(debug_path)
            print(f"🔍 Debug screenshot saved: {debug_path}")
        except:
            pass
finally:
    if driver:
        driver.quit()
        print("🔚 Browser closed")
