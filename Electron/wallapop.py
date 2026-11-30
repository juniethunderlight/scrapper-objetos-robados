import sys
from time import sleep
from urllib.parse import urlencode, urljoin

from selenium import webdriver
from selenium.common.exceptions import TimeoutException, WebDriverException
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait


def configurar_opciones():
    options = webdriver.ChromeOptions()
    options.add_experimental_option("excludeSwitches", ["enable-logging"])
    return options


def cargar_desde_url(url):
    driver = webdriver.Chrome(options=configurar_opciones())
    try:
        driver.set_page_load_timeout(30)
        driver.get(url)
    except WebDriverException:
        driver.quit()
        raise
    return driver


def pulsar_boton_terminos(driver):
    buttons = driver.find_elements(By.ID, "onetrust-accept-btn-handler")
    if buttons:
        buttons[0].click()


def montar_url(nombre_producto, latitud, longitud):
    params = {
        "keywords": nombre_producto,
        "longitude": longitud or "-3.69196",
        "latitude": latitud or "40.41956",
    }
    return "https://es.wallapop.com/search?" + urlencode(params)


def _titulo_de_tarjeta(card):
    for selector in ("h2", "h3", '[class*="title"]', '[class*="Title"]'):
        titles = card.find_elements(By.CSS_SELECTOR, selector)
        for title in titles:
            text = title.text.strip()
            if text:
                return text

    return (card.get_attribute("aria-label") or card.text).strip()


def sacar_info_de_tarjeta(cards, id_prod, workbook, worksheet, listaProductos):
    vistos = set()
    for card in cards:
        href = card.get_attribute("href")
        if not href:
            continue

        enlace = urljoin("https://es.wallapop.com", href)
        if "/item/" not in enlace or enlace in vistos:
            continue
        vistos.add(enlace)

        nombre_producto = _titulo_de_tarjeta(card)
        if not nombre_producto:
            continue

        worksheet.write(id_prod, 0, id_prod)
        worksheet.write(id_prod, 1, nombre_producto)
        worksheet.write(id_prod, 2, enlace)
        listaProductos[id_prod] = {nombre_producto: enlace}
        id_prod += 1

    return id_prod, listaProductos


def scrollAbajo(driver):
    altura_anterior = -1
    tarjetas_anteriores = -1
    vueltas_estables = 0

    for _ in range(50):
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight)")
        sleep(1)
        altura = driver.execute_script("return document.body.scrollHeight")
        cantidad = len(driver.find_elements(By.CSS_SELECTOR, 'a[href*="/item/"]'))

        if altura == altura_anterior and cantidad == tarjetas_anteriores:
            vueltas_estables += 1
            if vueltas_estables >= 3:
                return
        else:
            vueltas_estables = 0

        altura_anterior = altura
        tarjetas_anteriores = cantidad

    print("Wallapop: se alcanzó el límite de desplazamiento.", file=sys.stderr)


def main(nombre_producto, id_prod, workbook, worksheet, listaProductos, latitud, longitud):
    url = montar_url(nombre_producto, latitud, longitud)
    driver = cargar_desde_url(url)

    try:
        texto_pagina = driver.find_element(By.TAG_NAME, "body").text
        if "403 ERROR" in texto_pagina:
            raise WebDriverException(
                "Wallapop ha bloqueado la solicitud (HTTP 403); no se intentará sortear el bloqueo."
            )

        try:
            WebDriverWait(driver, 15).until(
                lambda browser: browser.find_elements(By.CSS_SELECTOR, 'a[href*="/item/"]')
                or "403 ERROR" in browser.find_element(By.TAG_NAME, "body").text
            )
        except TimeoutException:
            print(
                "Wallapop no mostró anuncios; la página puede haber cambiado o no tener resultados.",
                file=sys.stderr,
            )

        texto_pagina = driver.find_element(By.TAG_NAME, "body").text
        if "403 ERROR" in texto_pagina:
            raise WebDriverException(
                "Wallapop ha bloqueado la solicitud (HTTP 403); no se intentará sortear el bloqueo."
            )

        pulsar_boton_terminos(driver)
        scrollAbajo(driver)
        cards = driver.find_elements(By.CSS_SELECTOR, 'a[href*="/item/"]')
        id_prod, listaProductos = sacar_info_de_tarjeta(
            cards, id_prod, workbook, worksheet, listaProductos
        )
        return id_prod, listaProductos
    finally:
        driver.quit()
