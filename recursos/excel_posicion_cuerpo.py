import os
import time
import pandas as pd
from integridad import FUN_VALIDAR_INTEGRIDAD
from validador_de_cuerpo import FUN_OBTENER_POSICION_HOMBRO_IZQUIERDO, obtener_posicion_hombro_derecho, postura_valida_cuerpo,eliminar_fondo
from PIL import Image
from validador_de_color import validar_imagen_por_color

def exportar_a_excel(datos, directory):
    if not os.path.exists(directory):
        os.makedirs(directory)
    xlsx_files = [f for f in os.listdir(directory) if os.path.isfile(os.path.join(directory, f)) and f.endswith('.xlsx')]
    id = len(xlsx_files)+1
    writer = pd.ExcelWriter(f'{directory}/validacion{id}.xlsx', engine='xlsxwriter')
    df = pd.DataFrame(datos)
    df.to_excel(writer, sheet_name='Sheet1', index=False, header=False)
    workbook = writer.book
    worksheet = writer.sheets['Sheet1']
    center_format = workbook.add_format({'align': 'center', 'border': 1})  # Add 'border': 1 to the format
    bold_center_format = workbook.add_format({'align': 'center', 'border': 1, 'bold': True})  # Add 'bold': True to the format
    worksheet.write('A1','Ruta', bold_center_format)
    worksheet.merge_range('B1:C1', 'Tope inferior izquierdo', bold_center_format)
    worksheet.merge_range('D1:E1', 'Tope inferior derecho', bold_center_format)
    for i, row in df.iterrows():
        for j in range(len(row)):
            if i < 1:  # Apply bold format to the first two rows
                worksheet.write(i+1, j, row.iloc[j], bold_center_format)
            else:
                worksheet.write(i+1, j, row.iloc[j], center_format)
    writer.close()

ruta_carpeta='validated_color'

rutas_img = []
x_tope_inferior_izquierdo=[]
y_tope_inferior_izquierdo=[]
x_tope_inferior_derecho=[]
y_tope_inferior_derecho=[]

rutas_img.append("")
x_tope_inferior_izquierdo.append("x")
y_tope_inferior_izquierdo.append("y")
x_tope_inferior_derecho.append("x")
y_tope_inferior_derecho.append("y")

image_files = os.listdir(ruta_carpeta)

for image_file in image_files:
    ruta_imagen = os.path.join('../Todas_las_fotos/', image_file)
    hyperlink = f'=HYPERLINK("{ruta_imagen}", "{image_file}")'
    ruta_imagen = os.path.join(ruta_carpeta, image_file)
    if FUN_VALIDAR_INTEGRIDAD(ruta_imagen):
        if validar_imagen_por_color(ruta_imagen) and postura_valida_cuerpo(ruta_imagen):
            rutas_img.append(hyperlink)
            imagen=eliminar_fondo(ruta_imagen)
            posicion_hombro_izquierdo=FUN_OBTENER_POSICION_HOMBRO_IZQUIERDO(imagen)
            posicion_hombro_derecho=obtener_posicion_hombro_derecho(imagen)
            x_tope_inferior_izquierdo.append(posicion_hombro_izquierdo[0])
            y_tope_inferior_izquierdo.append(posicion_hombro_izquierdo[1])
            x_tope_inferior_derecho.append(posicion_hombro_derecho[0])
            y_tope_inferior_derecho.append(posicion_hombro_derecho[1])

arreglo = [
    ['Ruta', rutas_img],
    ['Posición x tope inferior izquierdo', x_tope_inferior_izquierdo],
    ['Posición y tope inferior izquierdo', y_tope_inferior_izquierdo],
    ['Posición x tope inferior derecho', x_tope_inferior_derecho],
    ['Posición y tope inferior derecho',y_tope_inferior_derecho]
]

datos = {item[0]: item[1] for item in arreglo}

exportar_a_excel(datos,ruta_carpeta)