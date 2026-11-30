# Aplicación para la búsqueda de objetos robados ofrecidos en webs de venta directa

> **Autora:** María Fernández Márquez  
> **Tutor:** Eduardo Guzmán De los Riscos  
> **Departamento:** Lenguajes y Ciencias de la Computación  
> **Institución:** E.T.S. Ingeniería Informática — Universidad de Málaga (UMA)  
> **Fecha:** Octubre 2022  
> **Presentación:** XVI Jornadas Internacionales de la Universidad de Málaga sobre Seguridad, Emergencias y Catástrofes

---

## 📋 1. Introducción

### Motivación
Dar respuesta a la necesidad de los equipos policiales de localizar y recuperar objetos robados o extraviados mediante una búsqueda automatizada en plataformas de segunda mano y venta directa, evitando revisiones manuales lentas y repetitivas.

### Objetivos
* Proporcionar una aplicación de escritorio que, a partir del nombre del producto y su ubicación (código postal, latitud y longitud), extraiga y consolide información de **eBay** y **Wallapop**.
* Agilizar los tiempos de búsqueda y sustituir los procesos manuales.
* Exportar los resultados recopilados en un archivo **Excel (`.xlsx`)** para su análisis.

---

## 🛠️ 2. Tecnologías utilizadas

* **Backend / Extracción de datos (Python):**
  * **eBay (web estática):** `requests`, `BeautifulSoup 4` (`bs4`), `xlsxwriter`.
  * **Wallapop (web dinámica):** `Selenium`, `webdriver-manager` (y soporte para driver nativo de Selenium), `xlsxwriter`.
* **Aplicación de escritorio (Frontend / Orquestación):**
  * `Electron JS`, `Node.js`, `HTML`, `JSON`.

---

## 🌐 3. Webs de venta directa

### eBay
* **Naturaleza:** Página con estructura HTML estática y paginación numerada.
* **Parámetros habituales de consulta:** término de búsqueda (`_nkw`), código postal (`_stpos`), radio/distancia (`_sadis`), preferencia de ubicación (`LH_PrefLoc`), entre otros.

### Wallapop
* **Naturaleza:** Aplicación web dinámica que carga resultados progresivamente mediante desplazamiento (*scroll*) y acciones en interfaz (aceptación de términos/cookies, botones de carga).
* **Información extraída:** identificador incremental, nombre/título limpio y URL directa del anuncio (`https://es.wallapop.com/item/<id>`).

---

## 📂 4. Estructura del proyecto

```text
├── Buscador de productos.bat   # Script de instalación de dependencias y arranque
├── Instalar/                   # Accesos directos para descarga de Node.js y Python
└── Electron/                   # Núcleo de la aplicación de escritorio y scripts Python
    ├── package.json            # Dependencias y configuración de Electron
    ├── package-lock.json
    ├── main.js                 # Proceso principal de Electron y gestión de subprocesos
    ├── preload.js              # Puente seguro entre interfaz y proceso principal
    ├── index.html              # Formulario de búsqueda (producto, CP, latitud, longitud)
    ├── app.py                  # Orquestador principal en Python (ID, lista y Excel)
    ├── wallapop.py             # Scraper dinámico para Wallapop (Selenium)
    └── ebay.py                 # Scraper estático para eBay (requests + BeautifulSoup)
```

---

## ⚙️ 5. Arquitectura y flujo de ejecución

### Orquestación (`app.py`)
1. **Inicialización:** recibe `nombreProducto`, `codigoPostal`, `latitud` y `longitud`, inicializa el contador de `ID = 1`, el diccionario `listaProductos` y el libro/hoja de `xlsxwriter`.
2. **Ejecución de Wallapop:** delega en `wallapop.py` pasando producto, latitud y longitud, y recoge el `ID` actualizado, la lista de productos y las escrituras en la hoja.
3. **Ejecución de eBay:** delega en `ebay.py` con el producto y el código postal, acumulando resultados a continuación.
4. **Finalización:** cierra el libro Excel y devuelve los resultados consolidados.

### Módulo `wallapop.py`
1. Construye la URL de búsqueda con palabra clave y coordenadas (`latitude` y `longitude`).
2. Inicia el navegador con Selenium.
3. Gestiona interacciones iniciales de la interfaz (aceptación de términos/cookies y botones de carga).
4. Realiza *scroll* progresivo para cargar todas las tarjetas de productos disponibles.
5. Lee cada tarjeta, limpia y formatea los datos, construye el enlace (`https://es.wallapop.com/item/...`) y actualiza `ID`, `listaProductos` y la hoja Excel.

### Módulo `ebay.py`
1. Prepara la URL de búsqueda y las cabeceras HTTP.
2. Descarga y parsea el HTML con `BeautifulSoup`, recorriendo los productos y avanzando por las páginas siguientes si existen.
3. Si la petición es bloqueada o falla (por ejemplo, `403 Forbidden`), captura la excepción de forma controlada y valida `soup is None` para no interrumpir la ejecución global.

### Interfaz en Electron (`index.html`, `main.js`, `preload.js`)
* `index.html` ofrece los campos de entrada (`*Producto`, `Código postal`, `Latitud`, `Longitud`) y el botón **Ejecutar app**.
* `preload.js` expone los métodos de ejecución y lectura de salida (`botonExecute`, `readFromPy`).
* `main.js` lanza el subproceso de Python y transmite eventos/salidas a la ventana.

---

## 🚀 6. Instalación y ejecución

### Requisitos previos
* Tener instalados **Python 3** y **Node.js** (incluidos como accesos directos en la carpeta `Instalar/`).

### Instalación automática (Windows)
Ejecuta el archivo **`Buscador de productos.bat`** en la raíz del proyecto para instalar automáticamente las dependencias de Python y lanzar Electron (`npm start`).

### Instalación y ejecución manual
```bash
# 1. Instalar dependencias de Python
pip install --upgrade pip
python -m pip install requests bs4 xlsxwriter selenium webdriver-manager

# 2. Entrar en la carpeta Electron e iniciar la aplicación
cd Electron
npm install
npm start
```

### Ejecución directa del script Python (ejemplo)
```bash
python "Electron\app.py" main "portatil" "29001" "36.7213" "-4.4214"
```

---

## 📌 7. Dificultades destacadas y estado actual

* **Ausencia de APIs públicas gratuitas:** necesidad de construir los extractores desde cero y mantener selectores/etiquetas frente a cambios en las webs.
* **Bloqueos anti-bot en eBay (`403 Forbidden`):** las peticiones directas con `requests` pueden recibir `403`; se ha añadido manejo de excepciones y comprobación de `soup is None` para evitar caídas y permitir que continúe el flujo.
* **Cambios en la interfaz dinámica de Wallapop y generación del `.xlsx`:** los selectores de tarjetas/botones y la ruta de cierre/guardado del Excel requieren revisión periódica cuando Wallapop actualiza su frontend o al ejecutar desde distintas rutas de trabajo.
* **Comunicación entre Electron y Python:** coordinación mediante subprocesos y métodos expuestos en `main.js` y `preload.js`.

---

## 🔮 8. Líneas futuras

* Convertir una dirección postal directamente en latitud y longitud mediante geocodificación.
* Extraer también la fotografía principal y descripción detallada de cada anuncio.
* Mejorar el diseño visual de la interfaz de escritorio con hojas de estilo CSS.
* Comparar automáticamente los resultados obtenidos con una plantilla o criterios predefinidos por el usuario.
