import xlsxwriter
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from time import sleep
from selenium.common.exceptions import NoSuchElementException
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import sys


def configurar_opciones():
    options = webdriver.ChromeOptions()
    options.add_experimental_option('excludeSwitches', ['enable-logging'])
    return options

def cargar_desde_url(url):
    driver = webdriver.Chrome(options=configurar_opciones())
    driver.get(url)
    driver.maximize_window()
    return driver

def pulsar_boton_terminos(driver):
    try:
        accept_terms_button = driver.find_element(By.XPATH, '/html/body/div[1]//div[1]/div[1]/div[2]/span[2]/a')
        accept_terms_button.click()
        return
    except NoSuchElementException:
        pass

    try:
        accept_terms_button = driver.find_element(By.ID, 'onetrust-accept-btn-handler')
        if accept_terms_button is not None:
            accept_terms_button.send_keys(Keys.RETURN)
    except NoSuchElementException:
        pass

def pulsar_boton_entendido(driver):
    try:
        entendido_button = driver.find_element(By.CLASS_NAME, 'Tooltip__cta')
        print(entendido_button)
        if(entendido_button is not None):
            entendido_button.click()
    except NoSuchElementException:
        pass

def limpiar_nombre_producto(nombre_producto):
    nombre_producto = nombre_producto.replace("ñ", "n")
    nombre_producto = nombre_producto.replace("á", "a")
    nombre_producto = nombre_producto.replace("é", "e")
    nombre_producto = nombre_producto.replace("í", "i")
    nombre_producto = nombre_producto.replace("ó", "o")
    nombre_producto = nombre_producto.replace("ú", "u")
    nombre_producto = nombre_producto.replace("ç", "c")
    nombre_producto = nombre_producto.encode("ascii", "ignore")
    nombre_producto = nombre_producto.decode()
    return nombre_producto

def retocar_nombre_producto(nombre_producto):
    nombre_producto = nombre_producto.lower()
    #QUITAR CARACTER
    nombre_producto = nombre_producto.replace(",", "")
    nombre_producto = nombre_producto.replace(";", "")
    nombre_producto = nombre_producto.replace(".", "")
    nombre_producto = nombre_producto.replace("/ ", "")
    nombre_producto = nombre_producto.replace("+ ", "")
    nombre_producto = nombre_producto.replace("!", "")
    nombre_producto = nombre_producto.replace("¡", "")
    nombre_producto = nombre_producto.replace(":", "")
    nombre_producto = nombre_producto.replace("#", "")
    #CAMBIAR POR GUIÓN
    nombre_producto = nombre_producto.replace("@", "-")
    nombre_producto = nombre_producto.replace("- ", "-")
    nombre_producto = nombre_producto.replace("/", "-")
    nombre_producto = nombre_producto.replace("+", "-")
    nombre_producto = nombre_producto.replace(" ", "-")
    return nombre_producto

def sacar_info_de_tarjeta(cards, id_prod, workbook, worksheet, listaProductos):
    for card in cards:

        nombre_producto = card.find_element(By.CLASS_NAME, 'ItemCard__title').text
        nombre_producto = limpiar_nombre_producto(nombre_producto)
        nombre_producto_retocado = retocar_nombre_producto(nombre_producto)

        enlace_a_foto = card.find_element(By.TAG_NAME, 'img').get_property("src")
        codigo_numerico = enlace_a_foto[54:63] #96 caracteres total

        enlace = 'https://es.wallapop.com/item/'+nombre_producto_retocado+'-'+codigo_numerico

        #HOJA
        worksheet.write(id_prod,0,id_prod)
        worksheet.write(id_prod,1,nombre_producto)
        worksheet.write(id_prod,2,enlace)

        #PRINT
        #print(id_prod, "-", nombre_producto,"\n", enlace, "\n")

        #DICCIONARIO
        listaProductos.update({id_prod : {nombre_producto:enlace} })
        #listaProductos[id_prod] = nombre_producto

        id_prod+=1

    return id_prod, listaProductos

def leer_tarjetas_pagina(driver, id_prod, workbook, worksheet, listaProductos):
    #detectar las tarjetas y sacar toda la info
    cards = driver.find_elements(By.CLASS_NAME,'ItemCardList__item')
    id_prod, listaProductos = sacar_info_de_tarjeta(cards, id_prod, workbook, worksheet, listaProductos)
    #espera final
    return id_prod, listaProductos

def pulsar_boton_mas(driver):
    try:
        btn = driver.find_element(By.ID, 'btn-load-more')
        btn_ver_mas = btn.find_element(By.CLASS_NAME, 'btn.btn-primary')
        btn_ver_mas.send_keys(Keys.RETURN)
    except:
        sleep(0.1)
        #print("No hay botón de ver más")


def scrollAbajo(driver):
    i=0
    last_height = driver.execute_script("return document.body.scrollHeight")
    while True:
        sleep(2)
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight)")
        new_height = driver.execute_script("return document.body.scrollHeight")
        #print(new_height)
        if new_height == last_height:
            #print("fin")
            break
        last_height = new_height

def imprimir_diccionario(listaProductos):
    for keys,values in listaProductos.items():
        print(keys,values)

def montar_url(nombre_producto, latitud, longitud):

    url ='https://es.wallapop.com/app/search?keywords='+nombre_producto

    if longitud != "":  url = url + '&longitude='+longitud
    else :              url = url + '&longitude=-3.69196'

    if latitud != "":   url = url + '&latitude='+latitud
    else:               url = url + '&latitude=40.41956'

    return url

#----------------------------------------------------------------

def main(nombre_producto, id_prod, workbook, worksheet, listaProductos, latitud, longitud):

    #DECLARAR URL
    url = montar_url(nombre_producto, latitud, longitud)

    #CARGAR NAVEGADOR
    driver = cargar_desde_url(url)
    sleep(5)

    #PULSAR BOTONES DE ACCIÓN
    pulsar_boton_terminos(driver)
    sleep(5)
    pulsar_boton_entendido(driver)
    pulsar_boton_mas(driver)

    #CARGAR TODOS LOS PRODUCTOS (SCROLL)
    scrollAbajo(driver)

    #LEER TODOS LOS PRODUCTOS
    id_prod, listaProductos = leer_tarjetas_pagina(driver, id_prod, workbook, worksheet, listaProductos)
    sleep(10)

    #TERMINAR
    imprimir_diccionario(listaProductos)
    return id_prod, listaProductos
