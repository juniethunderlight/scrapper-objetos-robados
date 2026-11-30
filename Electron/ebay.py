import sys
import requests
import re
import xlsxwriter
from bs4 import BeautifulSoup as b

def montar_url(nombre_producto,codigo_postal):

    url = 'https://www.ebay.es/sch/i.html?_nkw='+nombre_producto
    if codigo_postal != "":  url = url + '&_stpos='+codigo_postal+'&LH_PrefLoc=99&_sadis=10&_fspt=1' #(a menos de 10km con Código postal 28001 (acompañando lo de arriba)
    return url

def rescatar_contenido(url, headers):
    try:
        html = requests.get(url, headers=headers, timeout=15)
        html.raise_for_status()
        return b(html.text, "html.parser")
    except requests.exceptions.RequestException as err:
        print(f"No se pudo cargar eBay ({err}). Se omite eBay.")
        return None


def limpiar_nombre_producto(nombre_producto):
    nombre_producto = nombre_producto.replace("ñ", "n")
    nombre_producto = nombre_producto.replace("á", "a")
    nombre_producto = nombre_producto.replace("é", "e")
    nombre_producto = nombre_producto.replace("í", "i")
    nombre_producto = nombre_producto.replace("ó", "o")
    nombre_producto = nombre_producto.replace("ú", "u")
    nombre_producto = nombre_producto.replace("ü", "u")
    nombre_producto = nombre_producto.replace("ç", "c")
    nombre_producto = nombre_producto.encode("ascii", "ignore")
    nombre_producto = nombre_producto.decode()
    return nombre_producto

def sacar_info_productos(soup, id_prod, workbook, worksheet, listaProductos): #NO QUITA LAS LÍNEAS DE "SHOP ON EBAY"
    prods = soup.find(id="srp-river-results").findAll("li",{"class":"s-item s-item__pl-on-bottom"}) #Encontrar todas las tarjetas
    for p in prods:

        #DAR CON LOS PRODUCTOS
        nombre_producto = p.find("div",{"class":"s-item__title"}).text
        if nombre_producto is not None:
             nombre_producto = limpiar_nombre_producto(nombre_producto)
        #precio = p.find("span",{"class":"s-item__price"}).text
        enlace = p.find("a", {"class":"s-item__link"}).get('href')

        #HOJA
        worksheet.write(id_prod,0,id_prod)
        worksheet.write(id_prod,1,nombre_producto)
        worksheet.write(id_prod,2,enlace)

        #DICCIONARIO
        listaProductos.update({id_prod : {nombre_producto:enlace}})
        #listaProductos[id_prod] = nombre_producto

        #CONSOLA
        #print(id_prod,"-",nombre_producto,"\n", enlace, "\n")
        #print(id_prod, "-", nombre_producto,"-", enlace)

        id_prod+=1


    return id_prod, listaProductos


def hallarEncabezado(soup):
    resultadosTexto = soup.find("h1",{"class":"srp-controls__count-heading"})
    print("------------------------",resultadosTexto.text,"------------------------")

def siguientePagina(soup, url):
    url2 = ""
    try:    url2 = soup.find("a", {"class":"pagination__next icon-link"}).get('href')
    except: url2 = url
    return url2

def imprimir_diccionario(listaProductos):
    for keys,values in listaProductos.items():
        print(keys,values)

#--------------------------------------------------------------------------------------------------#

def main(nombre_producto, id_prod, workbook, worksheet, listaProductos, codigo_postal):

    #DECLARAR URL Y CABECERAS
    url = montar_url(nombre_producto, codigo_postal)
    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
        "Accept-Language": "es-ES,es;q=0.9,en;q=0.8",
    }

    #BUCLE DE BÚSQUEDA
    while True:

        #GUARDAR LA PÁGINA COMO SOUP
        soup = rescatar_contenido(url, headers)
        if soup is None:
            return id_prod, listaProductos

        #SACAR UNO A UNO LOS PRODUCTOS DE LA PÁGINA
        id_prod, listaProductos = sacar_info_productos(soup, id_prod, workbook, worksheet, listaProductos)

        #IR A LA SIGUIENTE PÁGINA, SI EXISTE
        url2 = siguientePagina(soup, url)
        if url in url2:
            break
        else:
            url = url2

    #FINALIZAR
    imprimir_diccionario(listaProductos)
    return id_prod, listaProductos
