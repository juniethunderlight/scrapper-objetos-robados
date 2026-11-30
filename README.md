# Aplicación para la búsqueda de objetos robados ofrecidos en webs de venta directa

> **Autora:** María Fernández Márquez  
> **Tutor:** Eduardo Guzmán De los Riscos  
> **Departamento:** Lenguajes y Ciencias de la Computación  
> **Institución:** E.T.S. Ingeniería Informática — Universidad de Málaga (UMA)  
> **Fecha:** Octubre 2022  
> **Presentación:** XVI Jornadas Internacionales de la Universidad de Málaga sobre Seguridad, Emergencias y Catástrofes

> **Aviso sobre eBay:** eBay puede bloquear las búsquedas y responder `403 Forbidden`. Cuando ocurra, no se podrán extraer sus anuncios y el Excel contendrá resultados parciales. La ausencia de anuncios de eBay en el archivo no significa que el producto no esté publicado allí; compruébalo directamente en eBay.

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
  * **Wallapop (web dinámica):** `Selenium` con gestión integrada del controlador de Chrome, `xlsxwriter`.
* **Aplicación de escritorio (Frontend / Orquestación):**
  * `Electron JS`, `Node.js`, `HTML`, `JSON`.

---

## 🌐 3. Webs de venta directa

### eBay
* **Naturaleza:** página HTML con resultados y paginación.
* **Consulta:** término de búsqueda y, opcionalmente, código postal y radio.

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
    ├── renderer.js             # Formulario, estado y salida de la búsqueda
    ├── index.html              # Formulario de búsqueda (producto, CP, latitud, longitud)
    ├── app.py                  # Orquestador principal en Python (ID, lista y Excel)
    ├── wallapop.py             # Scraper dinámico para Wallapop (Selenium)
    └── ebay.py                 # Scraper estático de eBay (requests + BeautifulSoup)
```

---

## ⚙️ 5. Arquitectura y flujo de ejecución

### Orquestación (`app.py`)
1. **Inicialización:** recibe `nombreProducto`, `codigoPostal`, `latitud` y `longitud`, inicializa el contador de `ID = 1`, el diccionario `listaProductos` y el libro/hoja de `xlsxwriter`.
2. **Ejecución de Wallapop:** delega en `wallapop.py` pasando producto, latitud y longitud; extrae los enlaces de anuncios de la página renderizada.
3. **Ejecución de eBay:** delega en `ebay.py` con el producto y el código postal, acumulando resultados a continuación.
4. **Finalización:** cierra el libro Excel incluso si falla un extractor y muestra la ruta del archivo generado.

### Módulo `wallapop.py`
1. Construye la URL de búsqueda codificando el producto y las coordenadas.
2. Inicia Chrome con Selenium y espera a que se carguen los enlaces de anuncios.
3. Acepta el aviso de cookies cuando aparece y realiza *scroll* hasta que dejan de cargarse anuncios.
4. Guarda el título y el enlace directo de cada anuncio, sin reconstruir URLs a partir de la posición de una imagen.
5. Cierra el navegador al terminar e informa si la web bloquea la solicitud o cambia.

### Módulo `ebay.py`
1. Construye la URL y solicita la página con cabeceras HTTP.
2. Parsea las tarjetas con `BeautifulSoup` y recorre las páginas siguientes.
3. Si eBay devuelve `403` o cambia el marcado, muestra un aviso y omite esa fuente sin fingir resultados.

### Interfaz en Electron (`index.html`, `main.js`, `preload.js`)
* `index.html` ofrece los campos de entrada (`*Producto`, `Código postal`, `Latitud`, `Longitud`) y el botón **Ejecutar app**.
* `renderer.js` recoge el formulario, inicia la búsqueda y muestra su estado, resultados y errores.
* `preload.js` expone una API mínima y segura mediante `contextBridge`.
* `main.js` lanza Python mediante IPC y devuelve la salida del proceso a la interfaz.

---

## 🚀 6. Instalación y ejecución

### Requisitos previos
* Tener instalados **Python 3** y **Node.js** (incluidos como accesos directos en la carpeta `Instalar/`).

### Instalación automática (Windows)
Ejecuta el archivo **`Buscador de productos.bat`** en la raíz del proyecto para instalar automáticamente las dependencias de Python y lanzar Electron (`npm start`).

### Instalación y ejecución manual
```bash
# 1. Instalar dependencias de Python
python -m pip install -r requirements.txt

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

* **Bloqueos de eBay (`403 Forbidden`):** el HTML no está disponible en ese caso, por lo que `BeautifulSoup` no puede extraer anuncios. La aplicación lo indica y omite eBay.
* **Cambios en la interfaz de eBay y Wallapop:** sus páginas pueden cambiar los selectores y el formato de los anuncios, por lo que la extracción requiere mantenimiento periódico.
* **Bloqueos de Wallapop:** la aplicación muestra el aviso si Chrome no puede cargar la búsqueda; no intenta evadir controles de acceso.
* **Cambios en Wallapop:** sus páginas son dinámicas y pueden cambiar los selectores o el formato de los anuncios, por lo que la extracción requiere mantenimiento periódico.
* **Comunicación entre Electron y Python:** se realiza por IPC; la interfaz muestra el estado, los errores y la ruta del Excel.

Las pruebas unitarias de los extractores se ejecutan con `python -m unittest discover -s Electron -p "test_*.py"`.

---

## 🔮 8. Líneas futuras

* Convertir una dirección postal directamente en latitud y longitud mediante geocodificación.
* Extraer también la fotografía principal y descripción detallada de cada anuncio.
* Mejorar el diseño visual de la interfaz de escritorio con hojas de estilo CSS.
* Comparar automáticamente los resultados obtenidos con una plantilla o criterios predefinidos por el usuario.
