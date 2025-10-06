from binance.client import Client

# 🔹 Configurar credenciales de Binance 🔹
API_KEY = ""
API_SECRET = ""

# 🔹 Crear cliente de Binance 🔹
client = Client(API_KEY, API_SECRET)

# 🔹 Obtener información del balance de la billetera 🔹
def obtener_saldo():
    try:
        cuenta = client.get_account()
        balances = cuenta["balances"]

        print("\n💰 Saldo de la billetera Spot:")
        for balance in balances:
            asset = balance["asset"]
            free = float(balance["free"])
            locked = float(balance["locked"])

            if free > 0 or locked > 0:  # Solo mostrar activos con saldo
                print(f"🔹 {asset}: {free} disponibles | {locked} bloqueados")

    except Exception as e:
        print(f"❌ Error al obtener saldo: {e}")

# 🔹 Ejecutar la función 🔹
obtener_saldo()
