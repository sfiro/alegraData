import requests
from requests.auth import HTTPBasicAuth
import pandas as pd
import time
import os
import calendar
from dotenv import load_dotenv
load_dotenv()

# ====== CONFIGURACIÓN MANUAL ======
# Reemplaza aquí con tus datos reales si las variables de entorno no funcionan
EMAIL = os.getenv("ALEGRA_EMAIL")
TOKEN = os.getenv("ALEGRA_TOKEN")
BASE_URL = "https://api.alegra.com/api/v1"
CARPETA_REPORTES = "reportes_mensuales"

if not os.path.exists(CARPETA_REPORTES):
    os.makedirs(CARPETA_REPORTES)

def extraer_datos_completos(factura):
    registros = []
    info_cabecera = {
        "invoice_id": factura.get("id"),
        "numero": factura.get("number"),
        "fecha": factura.get("date"),
        "cliente_nombre": factura.get("client", {}).get("name"),
        "estado": factura.get("status"),
        "total_factura": factura.get("total"),
    }
    for item in factura.get("items", []):
        detalle_item = {
            "item_id": item.get("id"),
            "item_nombre": item.get("name"),
            "cantidad": item.get("quantity"),
            "precio_unitario": item.get("price"),
            "total_item": item.get("total")
        }
        registros.append({**info_cabecera, **detalle_item})
    return registros

def descargar_rango_meses(anio, mes_inicio, mes_fin):
    # Formatear fechas correctamente para la API
    fecha_desde = f"{anio}-{str(mes_inicio).zfill(2)}-01"
    ultimo_dia = calendar.monthrange(anio, mes_fin)[1]
    fecha_hasta = f"{anio}-{str(mes_fin).zfill(2)}-{ultimo_dia}"
    
    start = 0
    limit = 30
    todos_los_registros = []
    
    print(f"🔎 Consultando Alegra desde {fecha_desde} hasta {fecha_hasta}...")

    while True:
        url = f"{BASE_URL}/invoices"
        params = {
            "start": start, 
            "limit": limit,
            "date_from": fecha_desde,
            "date_to": fecha_hasta
        }
        
        try:
            # Importante: Verificar que EMAIL y TOKEN sean strings válidos
            response = requests.get(
                url, 
                auth=HTTPBasicAuth(EMAIL, TOKEN), 
                params=params, 
                timeout=25
            )
            
            if response.status_code == 401:
                print("❌ Error 401: Credenciales incorrectas. Revisa tu EMAIL y TOKEN.")
                break
            
            if response.status_code == 429:
                print("⚠️ Límite alcanzado. Esperando...")
                time.sleep(10)
                continue
            
            if response.status_code != 200:
                print(f"❌ Error API {response.status_code}: {response.text}")
                break

            data = response.json()
            if not data:
                break

            for factura in data:
                todos_los_registros.extend(extraer_datos_completos(factura))
            
            start += limit
            print(f"📥 Progreso: {len(todos_los_registros)} registros encontrados...")

        except Exception as e:
            print(f"🌐 Error de red: {e}")
            break

    return pd.DataFrame(todos_los_registros)

def guardar_por_meses(df):
    if df.empty:
        print("⚠️ No se generaron archivos porque no se obtuvieron datos.")
        return

    df['fecha'] = pd.to_datetime(df['fecha'])
    df['periodo'] = df['fecha'].dt.strftime('%Y-%m')
    
    for periodo, datos_mes in df.groupby('periodo'):
        nombre_archivo = f"{CARPETA_REPORTES}/ventas_{periodo}.xlsx"
        datos_mes.to_excel(nombre_archivo, index=False)
        print(f"💾 Generado: {nombre_archivo}")

if __name__ == "__main__":
    print("--- Generador de Ventas por Meses (Corrección Auth) ---")
    try:
        # Ejemplo: Año 2024, Mes 9 al 12
        anio_input = int(input("Año (ej. 2024): "))
        mes_ini = int(input("Mes de inicio (1-12): "))
        mes_fin = int(input("Mes de fin (1-12): "))

        df_final = descargar_rango_meses(anio_input, mes_ini, mes_fin)
        guardar_por_meses(df_final)
            
    except ValueError:
        print("❌ Ingrese solo números.")