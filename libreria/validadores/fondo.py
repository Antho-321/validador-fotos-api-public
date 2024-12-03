import cv2
import numpy as np
import colorsys
from sklearn.cluster import KMeans

def FUN_VALIDAR_FONDO(pImagen:cv2):
    """
    Valida el fondo de una imagen

    Parámetros:
    imagen (cv2): Imagen abierta con OpenCV.imread.

    Devuelve:
    int: Diccionario con los datos y validación del fondo.
    """
    try:
        llistHsl = FUN_OBTENER_COLORES_DOMINANTES(pImagen)[0][1]
        lintPorcentajeBlancoImagen = FUN_OBTENER_PORCENTAJE_BLANCO(pImagen)

        lintSaturacion = llistHsl[1]
        lintLuminosidad = llistHsl[2]

        lbooPorcentajeBlancoImagen = lintPorcentajeBlancoImagen >= 18
        lbooBlancoNitido = (lintLuminosidad >= 98 and lintSaturacion <= 80) or (lintLuminosidad < 98 and lintLuminosidad > 90 and lintSaturacion < 30) #Validación blanco nítido
        
        ljsonDatosFondo = {
            "valido": str(lbooPorcentajeBlancoImagen and lbooBlancoNitido),
            "porcentaje_blanco": lintPorcentajeBlancoImagen,
            "h": llistHsl[0],
            "s": lintSaturacion,
            "l": lintLuminosidad
        }

        #Creación de mensaje en caso de no ser válido
        lObservaciones = ""
        if ljsonDatosFondo["valido"] == "False":
            lObservaciones = "Asegúrese que el fondo sea blanco (nítido), no tenga sombras y que usted no se encuentre lejos de la cámara..\n"

        return ljsonDatosFondo, lObservaciones
    except:
        return {
            'error': "Error al VALIDAR el fondo de la imagen",
            "valido": str(False)
        }, "Error en la validación del fondo"


def FUN_OBTENER_COLORES_DOMINANTES(pImagen:cv2, pintNumeroColores=10):
    """
    Identifica los colores dominantes en una imagen.

    Parámetros:
    - pImagen (cv2): Imagen abierta con OpenCV.imread.
    - pintNumeroColores (int): Número de colores dominantes a identificar.

    Devuelve:
    list: Una lista de tuplas ordenadas del color más claro al más oscuro. 
    Cada tupla contiene:
    - Un color dominante en formato RGB (Red, Green, Blue).
    - La conversión correspondiente a HSL (Hue, Saturation, Lightness).
    """
    # imagen = cv2.imread(pImagen)
    lImagenRgb = cv2.cvtColor(pImagen, cv2.COLOR_BGR2RGB)

    lPixeles = lImagenRgb.reshape(-1, 3)
    lKmeans = KMeans(n_clusters=pintNumeroColores)
    lKmeans.fit_predict(lPixeles)

    lColores = lKmeans.cluster_centers_
    lColoresDominantes = lColores.astype(int)
    lDatos = []

    for color in lColoresDominantes:
        lDatos.append((color, FUN_TRANSFORMAR_RGB_A_HSL(color)))

    return sorted(lDatos, key=lambda x: sum(x[0]), reverse=True)

def FUN_TRANSFORMAR_RGB_A_HSL(pColorRgb:list):
    """
    Transforma un arreglo de colores RGB en HSL.

    Parámetros:
    color_rgb (list): Una lista de tres enteros (Red, Green, Blue).

    Devuelve:
    tuple: Una tupla de tres enteros (Hue, Saturation, Lightness).
    """
    r, g, b = pColorRgb[0] / 255.0, pColorRgb[1] / 255.0, pColorRgb[2] / 255.0
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    h = h * 360.0
    s = s * 100.0
    l = l * 100.0

    return np.round((h, s, l))

def FUN_OBTENER_PORCENTAJE_BLANCO(pImagen:cv2):
    """
    Calcula el porcentaje de blancos en una imagen.

    Parámetros:
    imagen (cv2): Imagen abierta con OpenCV.imread.

    Devuelve:
    int: El porcentaje de blancos en la imagen.
    """
    
    llistColorRgbMinimo = np.array([240, 240, 240])
    llistColorRgbMaximo = np.array([255, 255, 255])
    
    lMascara = cv2.inRange(pImagen, llistColorRgbMinimo, llistColorRgbMaximo)
    lintPorcentajeDeBlanco = (lMascara > 0).mean() * 100

    return lintPorcentajeDeBlanco
