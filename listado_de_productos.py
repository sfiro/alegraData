import requests
from requests.auth import HTTPBasicAuth
import pandas as pd
import os
from dotenv import load_dotenv
load_dotenv()


# ====== CREDENCIALES ======
EMAIL = os.getenv("ALEGRA_EMAIL")
TOKEN = os.getenv("ALEGRA_TOKEN")

if not EMAIL or not TOKEN:
    raise ValueError("Las credenciales de ALEGRA no están configuradas. Por favor, defina las variables de entorno 'ALEGRA_EMAIL' y 'ALEGRA_TOKEN'.")

BASE_URL = "https://api.alegra.com/api/v1"

auth = HTTPBasicAuth(EMAIL, TOKEN)

headers = {
    "Accept": "application/json"
}


def obtener_items_unicos():
    start = 0
    limit = 30

    items = []
    ids_vistos = set()

    while True:
        url = f"{BASE_URL}/items?start={start}&limit={limit}"
        response = requests.get(url, auth=auth, headers=headers, timeout=10)

        if response.status_code != 200:
            print("Error:", response.status_code, response.text)
            break

        data = response.json()

        if not data:
            print("No hay más datos. Fin.")
            break

        nuevos = 0
        for item in data:
            if item["id"] not in ids_vistos:
                ids_vistos.add(item["id"])
                items.append(item)
                nuevos += 1

        print(
            f"Start {start} → recibidos: {len(data)} | "
            f"nuevos: {nuevos} | total únicos: {len(items)}"
        )

        start += limit

    return items

def obtener_todas_las_facturas():
    start = 0
    limit = 30
    facturas = []

    while True:
        url = f"{BASE_URL}/invoices?start={start}&limit={limit}"
        response = requests.get(url, auth=auth, headers=headers, timeout=10)

        if response.status_code != 200:
            print("Error:", response.status_code, response.text)
            break

        data = response.json()

        if not data:
            print("No hay más facturas.")
            break

        facturas.extend(data)
        print(f"Facturas descargadas: {len(facturas)}")

        start += limit

    return facturas

def extraer_productos_vendidos(facturas):
    registros = []

    for factura in facturas:
        invoice_id = factura.get("id")
        fecha = factura.get("date")
        estado = factura.get("status")

        # Opcional: solo ventas válidas
        if estado != "open" and estado != "closed":
            continue

        for item in factura.get("items", []):
            registros.append({
                "invoice_id": invoice_id,
                "date": fecha,
                "item_id": item.get("id"),
                "item_name": item.get("name"),
                "quantity": item.get("quantity"),
                "price": item.get("price"),
                "total": item.get("total")
            })

    return registros



def obtener_productos():
    url = f"{BASE_URL}/items"
    response = requests.get(url, auth=auth, headers=headers)

    if response.status_code == 200:
        return response.json()
    else:
        print("Error:", response.status_code, response.text)
        return None


if __name__ == "__main__":
    #productos = obtener_todos_los_productos()
    productos = obtener_items_unicos()
    print(f"\nTOTAL productos descargados: {len(productos)}")

    # Convertir a DataFrame
    df = pd.json_normalize(productos)

    # Guardar en Excel
    df.to_excel("productos_alegra.xlsx", index=False)

    # Guardar en CSV (opcional)
    df.to_csv("productos_alegra.csv", index=False, encoding="utf-8-sig")

    print("Archivos generados:")
    print("- productos_alegra.xlsx")
    print("- productos_alegra.csv")

# if __name__ == "__main__":
#     facturas = obtener_todas_las_facturas()
#     vendidos = extraer_productos_vendidos(facturas)

#     df_vendidos = pd.DataFrame(vendidos)

#     df_vendidos.to_excel("productos_vendidos.xlsx", index=False)
#     df_vendidos.to_csv("productos_vendidos.csv", index=False, encoding="utf-8-sig")

#     print("Archivo generado:")
#     print("- productos_vendidos.xlsx")


