import cv2
import numpy as np
import colorsys
import os
from PIL import Image
from sklearn.cluster import KMeans

def validar_imagen_por_color(ruta_imagen:str):
    """
    Evalúa si una imagen es válida basándose en su color.

    Parámetros:
    ruta_imagen (str): La ruta de la imagen a evaluar.

    Devuelve:
    bool: True si la imagen es válida, False si la imagen está truncada o el fondo no es válido.
    """
    if imagen_truncada(ruta_imagen):
        return False
    else:
        return validar_fondo(ruta_imagen)

def validar_fondo(ruta_imagen:str):
    """
    Determina:
    - Validez del fondo de una imagen mediante la evaluación del porcentaje de blancura.
    - Así como la luminosidad y saturación (hsl) del tono más blanco detectado en la imagen.

    De manera específica, verifica si:
        - El porcentaje de blancura es mayor que 23
        - El color blanco dominante cumple con condiciones de un blanco nítido (una o la otra):
            - La luminosidad (L) debe ser mayor o igual a 98 y la saturación (S) menor o igual a 80.
            - La luminosidad (L) debe estar entre 90 y 98 y la saturación (S) menor a 30.

    Parámetros:
    ruta_imagen (str): La ruta de la imagen a evaluar.

    Devuelve:
    bool: True si el fondo es considerado válido, False en caso contrario.
    """
    hsl = obtener_colores_dominantes(ruta_imagen)[0][1]
    porcentaje_blanco_imagen = porcentaje_blanco(ruta_imagen)
    
    saturacion = hsl[1]
    luminosidad = hsl[2]

    porcentaje_valido = porcentaje_blanco_imagen >= 18 and porcentaje_blanco_imagen<90
    blanco_nitido = (luminosidad >= 98 and saturacion <= 80) or (luminosidad < 98 and luminosidad > 90 and saturacion < 30) #Validación blanco nítido
    
    return porcentaje_valido and blanco_nitido

def obtener_colores_dominantes(ruta_imagen:str):
    """
    Identifica los colores dominantes en una imagen.

    Parámetros:
    - ruta_imagen (str): La ruta de la imagen a analizar.
    - num_colores (int): Número de colores dominantes a identificar.

    Devuelve:
    list: Una lista de tuplas ordenadas del color más claro al más oscuro. 
    Cada tupla contiene:
    - Un color dominante en formato RGB (Red, Green, Blue).
    - La conversión correspondiente a HSL (Hue, Saturation, Lightness).
    """
    imagen = cv2.imread(ruta_imagen)
    return obtener_colores_dominantes_imagen(imagen)

def obtener_colores_dominantes_imagen(imagen, num_colores=10):
    imagen_rgb = cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)

    pixeles = imagen_rgb.reshape(-1, 3)
    kmeans = KMeans(n_clusters=num_colores)
    kmeans.fit_predict(pixeles)

    colores = kmeans.cluster_centers_
    colores_dominantes = colores.astype(int)
    datos = []

    for color in colores_dominantes:
        datos.append((color, rgb_a_hsl(color)))

    return sorted(datos, key=lambda x: sum(x[0]), reverse=True)

def porcentaje_blanco(ruta_imagen:str):
    """
    Calcula el porcentaje de píxeles blancos que están en el rango de [240, 240, 240] a [255, 255, 255] (BGR).

    Parámetros:
    ruta_imagen (str): La ruta de la imagen a analizar.

    Devuelve:
    float: El porcentaje de píxeles blancos en la imagen.
    """
    imagen = cv2.imread(ruta_imagen)
    color_inferior = np.array([240, 240, 240])
    color_superior = np.array([255, 255, 255])
    mascara = cv2.inRange(imagen, color_inferior, color_superior)
    porcentaje_blanco = (mascara > 0).mean() * 100

    return porcentaje_blanco


def rgb_a_hsl(color_rgb):
    """
    Convierte un color de formato RGB a HSL.

    Parámetros:
    color_rgb (tuple): Una tupla que contiene los valores RGB del color, cada uno en el rango de 0 a 255.

    Devuelve:
    tuple: Una tupla que contiene los valores HSL del color, con:
    - Tono (H) en grados 
    - Saturación (S) en porcentaje. 
    - Luminosidad (L) en porcentaje.
    """
    r, g, b = color_rgb[0] / 255.0, color_rgb[1] / 255.0, color_rgb[2] / 255.0
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    h = h * 360.0
    s = s * 100.0
    l = l * 100.0

    return np.round((h, s, l))

def imagen_truncada(ruta_imagen):
    """
    Verifica si una imagen puede ser abierta y redimensionada sin errores.

    Parámetros:
    ruta_imagen (str): La ruta de la imagen a verificar.

    Devuelve:
    bool: False si la imagen puede ser abierta y redimensionada, True si ocurre un error.

    Arroja:
    OSError: Si la imagen no puede ser abierta o redimensionada.
    """
    try:
        Image.open(ruta_imagen).resize((150, 150))
        return False
    except OSError:
        return True


ruta_imagen=r'C:\Users\Administrador\Documents\INGENIERIA_EN_SOFTWARE\PRACTICAS\Primera_Revision\validator\results\sin_procesar\1723117030.jpg'
print(validar_fondo(ruta_imagen))

# for image_file in image_files:
#     image_path = ruta+"/"+image_file
#     porcentaje_color=porcentaje_blanco(image_path)
#     print("Ruta: ",image_path,"; Porcentaje de blanco: ",porcentaje_color)