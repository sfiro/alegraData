# Alegra API Client

Este proyecto es un cliente para interactuar con la API de Alegra. Permite obtener productos, facturas y otros datos relacionados con la gestión de un negocio.

## Requisitos

- Python 3.8 o superior
- Entorno virtual configurado

## Instalación

1. Clona este repositorio:
   ```bash
   git clone <URL_DEL_REPOSITORIO>
   ```

2. Navega al directorio del proyecto:
   ```bash
   cd alegra_cali_abstracto
   ```

3. Crea y activa un entorno virtual:
   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

4. Instala las dependencias:
   ```bash
   pip install -r requirements.txt
   ```

## Configuración

1. Crea un archivo `.env` en la raíz del proyecto con las siguientes variables:
   ```env
   ALEGRA_EMAIL=tu_correo@example.com
   ALEGRA_TOKEN=tu_token
   ```

2. Asegúrate de reemplazar `tu_correo@example.com` y `tu_token` con tus credenciales de Alegra.

## Uso

Ejecuta cualquiera de los scripts disponibles, por ejemplo:

```bash
python listado_de_productos.py
```

## Dependencias

Las dependencias del proyecto están listadas en el archivo `requirements.txt`. Asegúrate de instalar `python-dotenv` para manejar las variables de entorno.

## Contribuciones

Si deseas contribuir, por favor abre un issue o envía un pull request.

## Licencia

Este proyecto está bajo la licencia MIT.