from selenium import webdriver
from selenium.webdriver.firefox.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.firefox import GeckoDriverManager
from PIL import Image
from datetime import datetime
from dotenv import load_dotenv
import os
import time

load_dotenv()

GRAFANA_URL = os.getenv("GRAFANA_URL")
LOGIN_URL = os.getenv("GRAFANA_LOGIN_URL")
USER = os.getenv("GRAFANA_USER")
PASSWORD = os.getenv("GRAFANA_PASSWORD")
BUCKET_NAME = os.getenv("BUCKET_NAME")
NODES = os.getenv("NODES").split(", ")
ROOT_DIR = r"D:\Lumut\monit-srintami"

today = datetime.today()

def login_grafana(driver):
    try:
        print("Masuk ke Grafana...")
        driver.get(LOGIN_URL)
        time.sleep(2)
        user_input = driver.find_element(By.NAME, "user")
        pass_input = driver.find_element(By.NAME, "password")

        user_input.send_keys(USER)
        pass_input.send_keys(PASSWORD)

        driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
    except Exception as e:
        print("Gagal masuk ke Grafana:", e)

def create_directory_if_not_exists():
    try:
        print("Membuat direktori jika belum ada...")
        today = datetime.today()

        month_folder = today.strftime("%b%y").lower()

        day_folder = today.strftime("%d").lstrip("0") # ini kemarin diedit

        path_month = os.path.join(ROOT_DIR, month_folder)
        path_day = os.path.join(path_month, day_folder)

        os.makedirs(path_day, exist_ok=True)

        print("Folder dibuat:", path_day)
        return path_day
    except Exception as e:
        print("Gagal membuat folder:", e)

def change_bucket(driver):
    try:
        print("Mengubah bucket...")

        # Klik dropdown bucket (grafana default class)
        dropdowns = WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.css-1q0c0d5-grafana-select-value-container"))
        )
        dropdown = dropdowns[1]  # Asumsikan dropdown pertama adalah untuk bucket
        dropdown.click()
        time.sleep(1)

        # Pilih bucket berdasarkan text
        item = driver.find_element(
            By.XPATH,
            f"//span[contains(text(), '{BUCKET_NAME}')]"
        )
        item.click()
        time.sleep(1)

        print(f"Bucket berhasil diubah menjadi: {BUCKET_NAME}")
    except Exception as e:
        print("Gagal mengubah bucket:", e)

def hide_sidebar(driver):
    try:
        print("Menyembunyikan sidebar...")
        dock_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//*[@id="dock-menu-button"]'))
        )
        dock_button.click()
        time.sleep(1)
        print("Sidebar disembunyikan.")
    except Exception as e:
        print("Gagal menyembunyikan sidebar:", e)

def take_fullpage_screenshot(driver, output="grafana_fullpage.png"):
    try:
        print("Mengambil screenshot fullpage...")
        scroll_height = driver.execute_script("return document.body.scrollHeight")
        driver.set_window_size(1920, scroll_height)
        time.sleep(10)
        driver.save_screenshot(output)
        print("Screenshot disimpan:", output)
    except Exception as e:
        print("Gagal mengambil screenshot:", e)

def screenshot_fpmns_stat(driver, output_dir, url = "https://newsrintami.pln.co.id/fpmns-stat", max_height=300, max_width=400):
    try:
        driver.get(url)
        time.sleep(2)

        pre = driver.find_element(By.TAG_NAME, "pre")

        loc = pre.location
        size = pre.size

        # Screenshot full dulu
        tmp_file = "_full.png"
        driver.save_screenshot(tmp_file)

        img = Image.open(tmp_file)

        # Hitung batas crop
        left   = int(loc["x"])
        top    = int(loc["y"])
        right  = left + min(int(size["width"]), max_width)
        bottom = top + min(int(size["height"]), max_height)

        
        filename = f"fpmns-stat_{today.day}-{today.strftime('%B').lower()}-{today.year}.png"
        fullpath = os.path.join(output_dir, filename)

        cropped = img.crop((left, top, right, bottom))
        cropped.save(fullpath)

        driver.quit()
        os.remove(tmp_file)

        return fullpath

    except Exception as e:
        print("Error:", e)
        return None


def main():
    options = webdriver.FirefoxOptions()
    options.add_argument("--headless=new")
    options.add_argument("--width=1920")
    options.add_argument("--height=1080")

    driver = webdriver.Firefox(
        service=Service(GeckoDriverManager().install()),
        options=options
    )

    output_dir = create_directory_if_not_exists()

    login_grafana(driver)
    time.sleep(2)
    driver.get(GRAFANA_URL)
    time.sleep(2)
    hide_sidebar(driver)
    time.sleep(2)
    # change_bucket(driver)
    # time.sleep(1)

    for node in NODES:
        print("Memproses node:", node)
        dropdowns = WebDriverWait(driver, 10).until(
            EC.presence_of_all_elements_located((By.CSS_SELECTOR, "div.css-1q0c0d5-grafana-select-value-container"))
        )
        dropdown = dropdowns[2]
        dropdown.click()
        time.sleep(2)

        item = driver.find_element(
            By.XPATH,
            f"//span[contains(text(), '{node}')]"
        )
        item.click()
        time.sleep(2)
        filename = f"{node}_{today.day}-{today.strftime('%B').lower()}-{today.year}.png"
        fullpath = os.path.join(output_dir, filename)
        take_fullpage_screenshot(driver, output=fullpath)
        print(f"Screenshot untuk node {node} disimpan di {fullpath}")
    
    screenshot_fpmns_stat(driver, output_dir=output_dir)

    driver.quit()
if __name__ == "__main__":
    main()
