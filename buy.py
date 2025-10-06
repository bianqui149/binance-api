import time
import hmac
import hashlib
import requests
from urllib.parse import urlencode
from binance.client import Client


BASE_URL = "https://api.binance.com"



# 🔹 CONFIGURAR API KEY Y SECRET 🔹
API_KEY = ""
API_SECRET = ""

# 🔹 CONFIGURAR PRECIOS OBJETIVO 🔹
PRECIO_COMPRA = 99104.90  # Precio para comprar BTC con 10 USDT
PRECIO_VENTA = 99140.23   # Precio para vender BTC por 10 USDT
MONTO_USDT = 10        # Monto fijo de 10 USDT

client = Client(API_KEY, API_SECRET)


# 🔹 Función para firmar las solicitudes a la API
def firmar(params):
    query_string = urlencode(params)
    signature = hmac.new(API_SECRET.encode(), query_string.encode(), hashlib.sha256).hexdigest()
    return query_string + "&signature=" + signature

# 🔹 Obtener precio actual de BTC/USDT
def obtener_precio_actual():
    try:
        ticker = client.get_symbol_ticker(symbol="BTCUSDT")
        return float(ticker["price"])
    except Exception as e:
        print(f"❌ Error al obtener precio: {e}")
        return None

# 🔹 Función para convertir saldo usando Binance Convert
def convertir_saldo(from_asset, to_asset, amount):
    url = f"{BASE_URL}/sapi/v1/convert/getQuote"
    params = {
        "fromAsset": from_asset,
        "toAsset": to_asset,
        "fromAmount": amount,
        "walletType": "SPOT",
        "timestamp": int(time.time() * 1000),
    }
    
    headers = {"X-MBX-APIKEY": API_KEY}
    signed_params = firmar(params)

    try:
        response = requests.post(url, headers=headers, params=signed_params)
        data = response.json()
        
        if "quoteId" in data:
            quote_id = data["quoteId"]
            print(f"✅ Cotización obtenida para {amount} {from_asset} → {to_asset}: {data['toAmount']} {to_asset}")

            # Confirmar la conversión antes de que expire
            return confirmar_conversion(quote_id)
        else:
            print(f"⚠️ No se pudo obtener cotización: {data}")
            return False
    except Exception as e:
        print(f"❌ Error al convertir saldo: {e}")
        return False

# 🔹 Función para confirmar la conversión
def confirmar_conversion(quote_id):
    url = f"{BASE_URL}/sapi/v1/convert/acceptQuote"
    params = {
        "quoteId": quote_id,
        "timestamp": int(time.time() * 1000),
    }
    
    headers = {"X-MBX-APIKEY": API_KEY}
    signed_params = firmar(params)

    try:
        response = requests.post(url, headers=headers, params=signed_params)
        data = response.json()

        if "orderId" in data:
            print(f"✅ Conversión confirmada. Order ID: {data['orderId']}")
            return True
        else:
            print(f"⚠️ Error al confirmar conversión: {data}")
            return False
    except Exception as e:
        print(f"❌ Error al confirmar conversión: {e}")
        return False

# 🔹 Función para obtener el saldo de la billetera Spot
def obtener_saldo():
    try:
        balance = client.get_account()
        print("✅ Conexión exitosa. Saldo en Spot:")
        for asset in balance["balances"]:
            if float(asset["free"]) > 0:
                print(f"{asset['asset']}: {asset['free']}")
        return True
    except Exception as e:
        print(f"❌ Error al obtener saldo: {e}")
        return False

# 🔹 Bucle infinito para convertir automáticamente
while True:
    if obtener_saldo():
        precio_actual = obtener_precio_actual()

        if precio_actual:
            print(f"📈 Precio actual BTC: ${precio_actual:.2f}")

            if precio_actual <= PRECIO_COMPRA:
                print("🔹 Precio bajo detectado. Convirtiendo 10 USDT → BTC...")
                convertir_saldo("USDT", "BTC", MONTO_USDT)

            elif precio_actual >= PRECIO_VENTA:
                print("🔹 Precio alto detectado. Convirtiendo BTC → USDT...")
                cantidad_btc = round(MONTO_USDT / precio_actual, 8)  # Redondeamos a 8 decimales
                convertir_saldo("BTC", "USDT", cantidad_btc)

    print("⏳ Esperando 1 minuto antes de la siguiente verificación...")
    time.sleep(60)  # Espera 1 minuto antes de volver a verificar