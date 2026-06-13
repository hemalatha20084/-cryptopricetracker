from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import pandas as pd
import time

# Start Chrome
driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))

driver.get("https://coinmarketcap.com/")

wait = WebDriverWait(driver, 20)

# Wait for table
wait.until(
    EC.presence_of_element_located((By.CSS_SELECTOR, "tbody"))
)

time.sleep(5)

# Get rows
rows = driver.find_elements(By.CSS_SELECTOR, "tbody tr")[:100]

data = []

for row in rows:
    try:
        cols = row.find_elements(By.TAG_NAME, "td")

        if len(cols) < 10:
            continue

        rank = cols[1].text.strip()
        name_text = cols[2].text.strip()

        # Skip invalid rows
        if not rank.isdigit():
            continue

        lines = name_text.split("\n")
        name = lines[0] if len(lines) > 0 else ""
        symbol = lines[1] if len(lines) > 1 else ""

        price = cols[3].text.strip()
        change_1h = cols[4].text.strip()
        change_24h = cols[5].text.strip()
        change_7d = cols[6].text.strip()
        market_cap = cols[7].text.strip()
        volume_24h = cols[8].text.strip()
        circulating_supply = cols[9].text.strip()

        data.append([
            rank,
            name,
            symbol,
            price,
            change_1h,
            change_24h,
            change_7d,
            market_cap,
            volume_24h,
            circulating_supply
        ])

        # Stop after 10 coins
        if len(data) >= 10:
            break

    except Exception as e:
        print("Error:", e)

driver.quit()

# Create DataFrame
df = pd.DataFrame(data, columns=[
    "Rank",
    "Coin Name",
    "Symbol",
    "Price",
    "1h Change",
    "24h Change",
    "7d Change",
    "Market Cap",
    "Volume (24h)",
    "Circulating Supply"
])

# If somehow less than 10 rows, add placeholder rows
while len(df) < 10:
    df.loc[len(df)] = [
        len(df) + 1,
        "N/A",
        "N/A",
        "N/A",
        "N/A",
        "N/A",
        "N/A",
        "N/A",
        "N/A",
        "N/A"
    ]

# Save CSV
df.to_csv("crypto_prices.csv", index=False)

print("\nTop 10 Cryptocurrencies:\n")
print(df)

print("\nData saved successfully to crypto_prices.csv")