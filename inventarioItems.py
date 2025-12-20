import requests
from requests.auth import HTTPBasicAuth
import pandas as pd
import time
import os
from dotenv import load_dotenv
load_dotenv()


# ====== CONFIGURACIÓN ======
EMAIL = os.getenv("ALEGRA_EMAIL")
TOKEN = os.getenv("ALEGRA_TOKEN")
BASE_URL = "https://api.alegra.com/api/v1"
ARCHIVO_INVENTARIO = "inventario_real_alegra.xlsx"

def extraer_datos_item_final(item):
    """
    Extrae el stock asegurando que se capture de availableQuantity 
    o de la suma de todas las bodegas.
    """
    inv = item.get("inventory", {})
    
    # Alegra usa 'availableQuantity' o 'quantity' dependiendo de la versión/país
    # Intentamos obtener el valor más preciso disponible
    stock_general = inv.get("availableQuantity") 
    if stock_general is None:
        stock_general = inv.get("quantity", 0)

    # Si el stock general sigue siendo 0, revisamos el desglose por bodegas
    warehouses = inv.get("warehouses", [])
    if (stock_general == 0 or stock_general is None) and warehouses:
        stock_general = sum(float(w.get("quantity", 0)) for w in warehouses)

    return {
        "item_id": item.get("id"),
        "nombre": item.get("name"),
        "referencia": item.get("reference"),
        "cantidad_en_bodega": stock_general if stock_general is not None else 0,
        "costo_unitario": inv.get("unitCost", 0),
        "precio_venta": item.get("price", [{}])[0].get("price") if item.get("price") else 0,
        "tipo": item.get("type"),
        "activo": item.get("status")
    }

def descargar_inventario_definitivo():
    start = 0
    limit = 30
    buffer_items = []
    
    if os.path.exists(ARCHIVO_INVENTARIO):
        os.remove(ARCHIVO_INVENTARIO)

    print("🚀 Iniciando descarga profunda de inventario (incluyendo metadatos de stock)...")

    while True:
        # LLAVE DEL ÉXITO: Agregamos include_inventory=true
        url = f"{BASE_URL}/items"
        params = {
            "start": start, 
            "limit": limit,
            "include_inventory": "true" # <-- ESTO CARGA LOS VALORES REALES
        }
        
        try:
            response = requests.get(url, auth=HTTPBasicAuth(EMAIL, TOKEN), params=params, timeout=25)
            
            if response.status_code == 429:
                print("⚠️ Límite alcanzado. Esperando 10 segundos...")
                time.sleep(10)
                continue

            if response.status_code != 200:
                print(f"❌ Error: {response.status_code}")
                break

            data = response.json()
            if not data:
                break

            buffer_items.extend(data)
            start += limit
            print(f"Procesados {start} items...")

            # Guardado cada 100 para no perder info
            if len(buffer_items) >= 100:
                guardar_excel(buffer_items)
                buffer_items = []

        except Exception as e:
            print(f"🌐 Error de red: {e}")
            break

    if buffer_items:
        guardar_excel(buffer_items)
    
    print(f"\n✅ Proceso finalizado. Archivo: {ARCHIVO_INVENTARIO}")

def guardar_excel(lote):
    datos = [extraer_datos_item_final(i) for i in lote]
    df_nuevo = pd.DataFrame(datos)
    
    if not os.path.exists(ARCHIVO_INVENTARIO):
        df_nuevo.to_excel(ARCHIVO_INVENTARIO, index=False, engine='openpyxl')
    else:
        df_previo = pd.read_excel(ARCHIVO_INVENTARIO)
        pd.concat([df_previo, df_nuevo], ignore_index=True).to_excel(ARCHIVO_INVENTARIO, index=False)

if __name__ == "__main__":
    descargar_inventario_definitivo()