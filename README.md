# Binance Auto Converter (USDT ↔ BTC)

This script automatically converts **10 USDT** from your **spot wallet** between **USDT** and **BTC**, based on Bitcoin’s current price.

---

## 🚀 Features

- Fetches the **current BTC/USDT price** from the Binance API.  
- If the price **rises to or above 99,357 USD**, it converts **BTC → USDT**.  
- If the price **drops to or below 98,501 USD**, it converts **USDT → BTC**.  
- Uses only **10 USDT** from your available spot balance.  
- Runs continuously, checking every **1 minute**.

---

## ⚙️ Requirements

- Python 3.8 or higher  
- `requests` library

Install dependencies:

```bash
pip install requests
