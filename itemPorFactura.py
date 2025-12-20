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
ARCHIVO_FINAL = "reporte_detallado_ventas.xlsx"

if not EMAIL or not TOKEN:
    raise ValueError("Las credenciales de ALEGRA no están configuradas. Por favor, defina las variables de entorno 'ALEGRA_EMAIL' y 'ALEGRA_TOKEN'.")

def extraer_datos_completos(factura):
    """Extrae campos detallados de la factura y sus ítems."""
    registros = []
    
    # Datos de cabecera de la factura
    info_cabecera = {
        "invoice_id": factura.get("id"),
        "numero": factura.get("number"),
        "fecha": factura.get("date"),
        "vencimiento": factura.get("dueDate"),
        "cliente_id": factura.get("client", {}).get("id"),
        "cliente_nombre": factura.get("client", {}).get("name"),
        "estado": factura.get("status"),
        "moneda": factura.get("currency", {}).get("code"),
        "total_factura": factura.get("total"),
    }

    # Datos de cada ítem
    for item in factura.get("items", []):
        detalle_item = {
            "item_id": item.get("id"), # ID único del producto solicitado
            "item_referencia": item.get("reference"),
            "item_nombre": item.get("name"),
            "item_descripcion": item.get("description"),
            "cantidad": item.get("quantity"),
            "precio_unitario": item.get("price"),
            "descuento_porcentaje": item.get("discount"),
            "impuesto_porcentaje": item.get("tax", [{}])[0].get("percentage", 0) if item.get("tax") else 0,
            "total_item": item.get("total")
        }
        # Fusionar cabecera con el detalle del ítem
        registros.append({**info_cabecera, **detalle_item})
    
    return registros

def descargar_con_resiliencia():
    start = 0
    limit = 30
    buffer_facturas = []
    reintentos_maximos = 5

    if os.path.exists(ARCHIVO_FINAL):
        os.remove(ARCHIVO_FINAL)

    while True:
        url = f"{BASE_URL}/invoices"
        params = {"start": start, "limit": limit}
        
        intentos = 0
        response = None

        while intentos < reintentos_maximos:
            try:
                response = requests.get(url, auth=HTTPBasicAuth(EMAIL, TOKEN), params=params, timeout=20)
                
                if response.status_code == 200:
                    break # Éxito, salimos del bucle de reintentos
                
                if response.status_code == 429:
                    espera = (2 ** intentos) + 5 # Espera exponencial: 5, 7, 9... segundos
                    print(f"⚠️ Límite de API alcanzado. Esperando {espera} segundos para reintentar...")
                    time.sleep(espera)
                    intentos += 1
                else:
                    print(f"❌ Error inesperado {response.status_code}. Abortando.")
                    return

            except requests.exceptions.RequestException as e:
                print(f"🌐 Error de conexión: {e}. Reintentando en 10 seg...")
                time.sleep(10)
                intentos += 1

        if not response or response.status_code != 200:
            print("No se pudo recuperar información tras varios intentos.")
            break

        data = response.json()
        if not data:
            print("✅ Se han descargado todos los datos disponibles.")
            break

        buffer_facturas.extend(data)
        start += limit
        print(f"Descargadas: {start} facturas aprox...")

        # Guardado intermedio cada 100 facturas
        if len(buffer_facturas) >= 100:
            guardar_a_excel(buffer_facturas)
            buffer_facturas = []

    if buffer_facturas:
        guardar_a_excel(buffer_facturas)

def guardar_a_excel(lote):
    filas = []
    for f in lote:
        filas.extend(extraer_datos_completos(f))
    
    df_nuevo = pd.DataFrame(filas)
    
    if not os.path.exists(ARCHIVO_FINAL):
        df_nuevo.to_excel(ARCHIVO_FINAL, index=False, engine='openpyxl')
        print(f"💾 Checkpoint: Archivo inicial creado.")
    else:
        with pd.ExcelWriter(ARCHIVO_FINAL, engine='openpyxl', mode='a', if_sheet_exists='overlay') as writer:
            # Leer datos previos para anexar correctamente
            df_previo = pd.read_excel(ARCHIVO_FINAL)
            df_final = pd.concat([df_previo, df_nuevo], ignore_index=True)
            df_final.to_excel(writer, index=False)
        print(f"💾 Checkpoint: {len(df_nuevo)} registros nuevos anexados.")

if __name__ == "__main__":
    descargar_con_resiliencia()