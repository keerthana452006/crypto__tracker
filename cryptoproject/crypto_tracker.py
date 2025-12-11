from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service
import pandas as pd
import time
from datetime import datetime

# ----- CONFIG -----
HEADLESS = False   # change to True later if you want to run without opening Chrome
TOP_N = 10         # number of coins to scrape
CSV_FILE = "crypto_prices.csv"
# ------------------

options = Options()
if HEADLESS:
    options.add_argument("--headless=new")
options.add_argument("--no-sandbox")
options.add_argument("--disable-dev-shm-usage")
options.add_argument("--disable-gpu")

# automatically install matching ChromeDriver
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service, options=options)

try:
    driver.get("https://coinmarketcap.com/")
    time.sleep(7)   # wait for the page to fully load (increase if your internet is slow)

    rows = driver.find_elements(By.XPATH, '//table//tbody//tr')[:TOP_N]

    data = []
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for r in rows:
        # safe XPaths for name/price/change/marketcap (works for typical layout)
        try:
            name = r.find_element(By.XPATH, './/td[3]//p[1]').text.strip()
        except:
            name = r.find_element(By.XPATH, './/td[3]//a').text.strip()
        try:
            price = r.find_element(By.XPATH, './/td[4]//span').text.strip()
        except:
            price = ""
        try:
            change_24h = r.find_element(By.XPATH, './/td[5]//span').text.strip()
        except:
            change_24h = ""
        try:
            market_cap = r.find_element(By.XPATH, './/td[7]//p').text.strip()
        except:
            market_cap = ""

        data.append([ts, name, price, change_24h, market_cap])

    df = pd.DataFrame(data, columns=["Timestamp", "Coin Name", "Price", "24h Change", "Market Cap"])
    header = not pd.io.common.file_exists(CSV_FILE)
    df.to_csv(CSV_FILE, mode='a', index=False, header=header)

    print(f"Saved {len(df)} rows to {CSV_FILE}")

finally:
    driver.quit()
