# Resumen del Proyecto

Este proyecto es un escáner de red basado en web. Permite a los usuarios escanear una red local para descubrir dispositivos activos. La aplicación consta de un backend en Python y un frontend en JavaScript.

**Backend:**
- **Framework:** FastAPI
- **Lógica Principal:** Utiliza la librería Scapy para realizar escaneos ARP y descubrir dispositivos en la red.
- **Funcionalidad:**
    - Expone un endpoint de API para iniciar un escaneo de red.
    - Almacena los dispositivos descubiertos en memoria.
    - Rastrea el estado de los dispositivos (activos/inactivos).
    - Proporciona endpoints para recuperar la lista de dispositivos descubiertos y para limpiar la lista de dispositivos.

**Frontend:**
- **Tecnología:** JavaScript, HTML y CSS puro.
- **Funcionalidad:**
    - Proporciona una interfaz de usuario para introducir el rango de red a escanear.
    - Se comunica con la API del backend para iniciar escaneos y obtener datos de los dispositivos.
    - Muestra la lista de dispositivos descubiertos con su dirección IP, dirección MAC, nombre de host y estado.

# Construcción y Ejecución

## Backend

1.  **Instalar Dependencias:**
    ```bash
    pip install -r requirements.txt
    ```

2.  **Ejecutar la Aplicación:**
    ```bash
    uvicorn app:app --reload
    ```
    El backend se ejecutará en `http://localhost:8000`.

## Frontend

1.  **Servir el Frontend:**
    Puedes usar un servidor HTTP simple para servir los archivos del frontend. Por ejemplo, usando el servidor incorporado de Python:
    ```bash
    python -m http.server
    ```
    El frontend será accesible en `http://localhost:8000` (o en otro puerto si especificas uno).

**Nota:** Para que la aplicación funcione correctamente, el backend y el frontend deben ejecutarse simultáneamente. El frontend espera que el backend se ejecute en `http://localhost:8000`.

# Convenciones de Desarrollo

- El código del backend se encuentra en `app.py`.
- El código del frontend está en `index.html`, `styles.css` y `app.js`.
- El backend de Python sigue las convenciones estándar de FastAPI.
- El frontend utiliza JavaScript puro para toda su lógica.
- El proyecto utiliza un entorno virtual para las dependencias de Python, ubicado en el directorio `venv`.