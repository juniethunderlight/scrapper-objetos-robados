from enum import Enum
from typing import Literal

import xlsxwriter
import wallapop as w
import ebay as e
import sys
import os
import cgi
form_inputs = cgi.FieldStorage()

def main(nombre_producto, codigo_postal, latitud, longitud):

    #1.1. DECLARAR VARIABLES
    id_prod = 1
    listaProductos = {} #dictionary
    wb_path = os.path.abspath(os.path.join(os.getcwd(), os.pardir))
    nombre_workbook = "Resultados de " + nombre_producto + ".xlsx"

    #1.2. WORKBOOK
    workbook = xlsxwriter.Workbook(os.path.abspath(os.path.join(wb_path, nombre_workbook)))
    worksheet = workbook.add_worksheet()
    worksheet.write('A1', 'ID')
    worksheet.write('B1', 'Producto')
    worksheet.write('C1', 'Enlace')

    #2. EJECUTAR WALLAPOP.PY
    id_prod, listaProductos = w.main(nombre_producto, id_prod, workbook, worksheet, listaProductos, latitud, longitud) #print("------------------------------------------------")

    #3. EJECUTAR EBAY.PY
    id_prod, listaProductos = e.main(nombre_producto, id_prod, workbook, worksheet, listaProductos, codigo_postal)

    #4. FINALIZAR
    workbook.close()
    return listaProductos

if __name__ == "__main__":
    args = sys.argv
    # args[0] = current file
    # args[1] = function name
    # args[2:] = function args : (*unpacked)
    globals()[args[1]](*args[2:])
