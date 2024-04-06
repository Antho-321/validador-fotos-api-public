import cv2
import numpy as np
import colorsys
from PIL import Image
from sklearn.cluster import KMeans

# def FUN_VALIDAR_FONDO(pImagen:cv2):
#     try:
        
#     except:
#         return {
#             'error': "Error al VALIDAR el color del fondo de la imagen"
#         }

def FUN_OBTENER_COLORES_DOMINANTES(pImagen:cv2, pintNumeroColores=10):
    """
    Identifica los colores dominantes en una imagen.

    Parámetros:
    - limagen (str): La ruta de la imagen a analizar.
    - num_colores (int): Número de colores dominantes a identificar.

    Devuelve:
    list: Una lista de tuplas ordenadas del color más claro al más oscuro. 
    Cada tupla contiene:
    - Un color dominante en formato RGB (Red, Green, Blue).
    - La conversión correspondiente a HSL (Hue, Saturation, Lightness).
    """
    imagen = cv2.imread(ruta_imagen)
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