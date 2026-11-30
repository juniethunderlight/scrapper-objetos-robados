import sys
from urllib.parse import urlencode, urljoin

import requests
from bs4 import BeautifulSoup


def montar_url(nombre_producto, codigo_postal):
    params = {"_nkw": nombre_producto}
    if codigo_postal:
        params.update(
            {
                "_stpos": codigo_postal,
                "LH_PrefLoc": "99",
                "_sadis": "10",  # A menos de 10 km del código postal indicado.
                "_fspt": "1",
            }
        )
    return "https://www.ebay.es/sch/i.html?" + urlencode(params)


def rescatar_contenido(url, headers):
    try:
        response = requests.get(url, headers=headers, timeout=15)
        response.raise_for_status()
    except requests.exceptions.RequestException as error:
        print(f"No se pudo cargar eBay ({error}). Se omite eBay.", file=sys.stderr)
        return None

    return BeautifulSoup(response.text, "html.parser")


def sacar_info_productos(soup, id_prod, workbook, worksheet, listaProductos):
    if soup is None:
        return id_prod, listaProductos

    contenedor = soup.find(id="srp-river-results")
    if contenedor is None:
        print(
            "eBay no devolvió el contenedor de resultados; la página pudo cambiar o bloquear la búsqueda.",
            file=sys.stderr,
        )
        return id_prod, listaProductos

    # DAR CON LOS PRODUCTOS
    for producto in contenedor.select("li.s-item"):
        titulo = producto.select_one(".s-item__title")
        enlace = producto.select_one("a.s-item__link")
        nombre = titulo.get_text(" ", strip=True) if titulo else ""
        url_producto = enlace.get("href") if enlace else None

        # DESCARTA LAS LÍNEAS "SHOP ON EBAY"
        if not nombre or nombre.lower() == "shop on ebay" or not url_producto:
            continue

        # HOJA
        worksheet.write(id_prod, 0, id_prod)
        worksheet.write(id_prod, 1, nombre)
        worksheet.write(id_prod, 2, url_producto)

        # DICCIONARIO
        listaProductos[id_prod] = {nombre: url_producto}
        id_prod += 1

    return id_prod, listaProductos


def siguientePagina(soup, url):
    if soup is None:
        return None
    enlace = soup.select_one('a[rel="next"], a.pagination__next, a.pagination__next.icon-link')
    href = enlace.get("href") if enlace else None
    return urljoin(url, href) if href else None


def main(nombre_producto, id_prod, workbook, worksheet, listaProductos, codigo_postal):
    #DECLARAR URL Y CABECERAS
    url = montar_url(nombre_producto, codigo_postal)
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/158.0.8127.37 Safari/537.36"
        ),
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
    }

    visitadas = set()
    #BUCLE DE BÚSQUEDA
    while url and url not in visitadas and len(visitadas) < 20:
        visitadas.add(url)
        #GUARDAR LA PÁGINA COMO SOUP
        soup = rescatar_contenido(url, headers)
        if soup is None:
            break

        #SACAR UNO A UNO LOS PRODUCTOS DE LA PÁGINA
        id_prod, listaProductos = sacar_info_productos(
            soup, id_prod, workbook, worksheet, listaProductos
        )
        #IR A LA SIGUIENTE PÁGINA, SI EXISTE
        url = siguientePagina(soup, url)

    if len(visitadas) == 20 and url:
        print("eBay: se alcanzó el límite de 20 páginas.", file=sys.stderr)

    #FINALIZAR
    return id_prod, listaProductos
