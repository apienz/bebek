import os
import time
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# --- Muat private key ---
def load_private_key():
    with open(os.path.expanduser("~/.env")) as f:
        for line in f:
            if line.startswith("PRIVATE_KEY="):
                return line.strip().split("=", 1)[1]
    raise Exception("PRIVATE_KEY tidak ditemukan")

PRIVATE_KEY = load_private_key()
PASSWORD = "SecurePass123!"  # Sandi MetaMask (lokal saja)

PROFILE_DIR = "/root/chrome-cashcow-profile"
EXTENSION_PATH = "/root/cashcow-bot/metamask-extension"

def human_delay(min_sec=1, max_sec=4):
    time.sleep(random.uniform(min_sec, max_sec))

# --- Setup Chrome (Chromium) ---
chrome_options = Options()
chrome_options.add_argument(f"user-data-dir={PROFILE_DIR}")
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--disable-gpu")
chrome_options.add_argument("--disable-extensions-except=" + EXTENSION_PATH)
chrome_options.add_argument("--load-extension=" + EXTENSION_PATH)
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_argument("--user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
chrome_options.add_experimental_option('useAutomationExtension', False)

# Nonaktifkan fitur yang bisa deteksi bot
chrome_options.add_argument("--disable-web-security")
chrome_options.add_argument("--allow-running-insecure-content")

driver = webdriver.Chrome(service=Service("/usr/bin/chromedriver"), options=chrome_options)
driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

try:
    print("[*] Memulai setup MetaMask...")
    driver.get("chrome-extension://nkbihfbeogaeaoehlefnkodbefgpgknn/home.html#onboarding/welcome")
    human_delay(3, 5)

    # Cek apakah sudah di-setup
    if "home.html" not in driver.current_url:
        # Belum diimpor → lakukan impor
        try:
            import_btn = WebDriverWait(driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Import wallet')]"))
            )
            import_btn.click()
            human_delay(1, 2)

            agree = driver.find_element(By.XPATH, "//button[contains(text(), 'I Agree')]")
            agree.click()
            human_delay(1, 2)

            # Masukkan private key
            inputs = driver.find_elements(By.XPATH, "//input[@type='password']")
            inputs[0].send_keys(PRIVATE_KEY)
            for i in range(1, len(inputs)):
                inputs[i].send_keys("")

            # Password
            pwd_inputs = driver.find_elements(By.CSS_SELECTOR, "input[autocomplete='new-password']")
            for inp in pwd_inputs:
                inp.send_keys(PASSWORD)

            # Centang
            checkbox = driver.find_element(By.CSS_SELECTOR, "input[type='checkbox']")
            if not checkbox.is_selected():
                checkbox.click()

            human_delay(1, 2)
            driver.find_element(By.XPATH, "//button[contains(text(), 'Import')]").click()
            human_delay(3, 5)

            # All Done
            driver.find_element(By.XPATH, "//button[contains(text(), 'All Done')]").click()
            print("[✅] MetaMask berhasil diimpor!")
        except Exception as e:
            print("[!] Gagal setup MetaMask:", e)
    else:
        print("[ℹ️] MetaMask sudah dikonfigurasi.")

    # === Buka CashCow ===
    print("[*] Membuka CashCow.gg...")
    driver.get("https://cashcow.gg")
    human_delay(5, 8)

    # Connect Wallet
    connect_btn = WebDriverWait(driver, 15).until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Connect Wallet')]"))
    )
    connect_btn.click()
    human_delay(3, 5)

    # Tunggu popup MetaMask
    main = driver.current_window_handle
    WebDriverWait(driver, 10).until(lambda d: len(d.window_handles) > 1)
    for handle in driver.window_handles:
        if handle != main:
            driver.switch_to.window(handle)
            break

    # Klik Connect di popup
    try:
        next_btn = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Next')]"))
        )
        next_btn.click()
        human_delay(1, 2)
    except:
        pass

    connect_mm = WebDriverWait(driver, 5).until(
        EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Connect')]"))
    )
    connect_mm.click()

    driver.switch_to.window(main)
    human_delay(4, 7)

    # Klaim Free Spin
    try:
        spin_btn = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(text(), 'Free Spin')]"))
        )
        spin_btn.click()
        print("[✅] Spin harian berhasil diklaim!")
    except Exception as e:
        print("[ℹ️] Tidak bisa klaim:", e)

    human_delay(5, 10)

finally:
    driver.quit()
