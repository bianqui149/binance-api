import time
from binance.client import Client
from binance.exceptions import BinanceAPIException

# 🔹 CONFIGURAR API KEY Y SECRET 🔹
API_KEY = ""
API_SECRET = ""
client = Client(API_KEY, API_SECRET)

# 🔹 CONFIGURAR PRECIOS OBJETIVO 🔹
PRECIO_COMPRA = 96000.00  # Precio para comprar BTC con USDT
PRECIO_VENTA = 99550.00   # Precio para vender BTC por USDT

# 🔹 Función para obtener saldo 🔹
def obtener_saldo(moneda):
    try:
        cuenta = client.get_asset_balance(asset=moneda)
        return float(cuenta["free"])
    except BinanceAPIException as e:
        print(f"❌ Error al obtener saldo de {moneda}: {e}")
        return 0

# 🔹 Función para obtener el precio actual del mercado 🔹
def obtener_precio_actual():
    try:
        ticker = client.get_symbol_ticker(symbol="BTCUSDT")
        return float(ticker["price"])
    except BinanceAPIException as e:
        print(f"❌ Error al obtener precio: {e}")
        return None

# 🔹 Obtener el tamaño mínimo de orden para BTC 🔹
def obtener_tamano_minimo():
    try:
        info = client.get_symbol_info("BTCUSDT")
        for filtro in info["filters"]:
            if filtro["filterType"] == "LOT_SIZE":
                return float(filtro["minQty"])  # Mínimo permitido
    except BinanceAPIException as e:
        print(f"❌ Error al obtener tamaño mínimo de orden: {e}")
        return 0.0001  # Valor por defecto si hay error

# 🔹 Función para comprar BTC con saldo total de USDT 🔹
def comprar_btc():
    saldo_usdt = int(obtener_saldo("USDT") * 10**4) / 10**4
    
    if saldo_usdt <= 0:
        print("⚠️ No hay saldo USDT suficiente para comprar BTC.")
        return
    
    try:
        # Usar todo el saldo disponible en USDT
        orden = client.order_market_buy(
            symbol="BTCUSDT",
            quoteOrderQty=saldo_usdt  # Usar todo el saldo disponible
        )
        print(f"✅ BTC comprado: {orden}")
    except BinanceAPIException as e:
        print(f"❌ Error al comprar BTC: {e}")

# 🔹 Función para vender BTC por USDT (con saldo completo de BTC) 🔹
def vender_btc():
    saldo_btc = int(obtener_saldo("BTC") * 10**4) / 10**4
    tamano_minimo = obtener_tamano_minimo()

    if saldo_btc < tamano_minimo:
        print(f"⚠️ No hay suficiente BTC para vender (Mínimo: {tamano_minimo} BTC).")
        return

    # Usar todo el saldo disponible en BTC
    try:
        orden = client.order_market_sell(
            symbol="BTCUSDT",
            quantity=saldo_btc  # Usar todo el saldo disponible en BTC
        )
        print(f"✅ BTC vendido: {orden}")
    except BinanceAPIException as e:
        print(f"❌ Error al vender BTC: {e}")

# 🔹 Bucle infinito para revisar el precio cada 30 segundos 🔹
while True:
    precio_actual = obtener_precio_actual()
    
    if precio_actual:
        print(f"📈 Precio actual de BTC: ${precio_actual:.2f}")

        if precio_actual <= PRECIO_COMPRA:
            print("🔹 Precio alcanzó el nivel de COMPRA. Comprando BTC...")
            comprar_btc()
        elif precio_actual >= PRECIO_VENTA:
            print("🔹 Precio alcanzó el nivel de VENTA. Vendiendo BTC...")
            vender_btc()
    
    print("⏳ Esperando 30 segundos antes de la siguiente verificación...")
    time.sleep(30)  # Esperar 30 segundos 
