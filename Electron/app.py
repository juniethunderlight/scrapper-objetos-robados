import re
import sys
from pathlib import Path

import xlsxwriter
import wallapop as w
import ebay as e
from selenium.common.exceptions import WebDriverException


def main(nombre_producto, codigo_postal, latitud, longitud):
    nombre_archivo = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", nombre_producto).strip(" .")
    if not nombre_archivo:
        nombre_archivo = "busqueda"

    ruta_resultados = Path(__file__).resolve().parents[1] / f"Resultados de {nombre_archivo}.xlsx"
    workbook = xlsxwriter.Workbook(str(ruta_resultados))
    worksheet = workbook.add_worksheet()
    worksheet.write("A1", "ID")
    worksheet.write("B1", "Producto")
    worksheet.write("C1", "Enlace")

    id_prod = 1
    lista_productos = {}
    try:
        try:
            id_prod, lista_productos = w.main(
                nombre_producto,
                id_prod,
                workbook,
                worksheet,
                lista_productos,
                latitud,
                longitud,
            )
        except WebDriverException as error:
            print(f"No se pudo completar Wallapop: {error}", file=sys.stderr)
            id_prod = max(lista_productos, default=0) + 1

        id_prod, lista_productos = e.main(
            nombre_producto,
            id_prod,
            workbook,
            worksheet,
            lista_productos,
            codigo_postal,
        )
    finally:
        workbook.close()

    print(f"Anuncios guardados: {len(lista_productos)}")
    print(f"Archivo: {ruta_resultados}")
    return lista_productos


if __name__ == "__main__":
    if len(sys.argv) != 6 or sys.argv[1] != "main":
        raise SystemExit(
            "Uso: python app.py main <producto> <codigo_postal> <latitud> <longitud>"
        )

    main(*sys.argv[2:])
