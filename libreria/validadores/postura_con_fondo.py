import os
import io
from PIL import Image, ImageEnhance
import requests
import cv2

def FUN_VALIDAR_COLOR(pColor: tuple) -> bool:
    """
    Valida si un color está dentro de un rango específico

    :parametro pColor: tupla que representa un color (R, G, B, A)
    :return: True si el color está dentro del rango, False en caso contrario
    """
    return FUN_COMPARAR_COLOR(pColor, -1, 110, True)

def FUN_COMPARAR_COLOR(pColor: list, pTipoComparacion: int, pValorComparacion: int, pVerificarTransparencia: bool) -> bool:
    """
    Compara los valores de un color en rgba con un valor de comparación dado, según el tipo de comparación.

    :parametro pColor: Una lista de valores que representan un color en rgba.
    :parametro pTipoComparacion: El tipo de comparación a realizar.
    :parametro pValorComparacion: El valor contra el cual se compararán los valores del color.
                             -1 para menor que, 0 para igual, 1 para mayor que.
    :parametro pVerificarTransparencia: Un booleano que indica si se debe verificar la transparencia (el cuarto valor en la lista).
    :return: Un booleano que indica si los valores cumplen con la condición de comparación.
    """
    lbooResultado = True
    for lintPosicion in range(len(pColor)):
        if not pVerificarTransparencia and lintPosicion == 3:
            break
        match pTipoComparacion:
            case -1:
                lbooResultado &= pColor[lintPosicion] < pValorComparacion
            case 0:
                lbooResultado &= pColor[lintPosicion] == pValorComparacion
            case 1:
                lbooResultado &= pColor[lintPosicion] > pValorComparacion
    return lbooResultado

def FUN_OBTENER_POSICION_HOMBRO_IZQUIERDO(pImagen: Image.Image) -> tuple:
    """
    Obtiene la posición del hombro izquierdo de una persona en una imagen

    :parametro pImagen: objeto de imagen PIL donde se buscará el hombro izquierdo
    :return: Una tupla con la posición (x, y) del hombro izquierdo, o (-1, -1) si no se encuentra
    """
    lintColumnas, lintFilas = pImagen.size
    for lintPosicionColumna in range(lintColumnas):
        for lintPosicionFila in range(lintFilas-1, -1, -1):
            if not FUN_VALIDAR_COLOR(pImagen.getpixel((lintPosicionColumna, lintPosicionFila-1))):
                return (lintPosicionColumna, lintPosicionFila)
    return (-1, -1)

def FUN_OBTENER_POSICION_HOMBRO_DERECHO(pImagen: Image.Image) -> tuple:
    """
    Obtiene la posición del hombro derecho de una persona en una imagen.

    :parametro pImagen: Una imagen de la cual obtener la posición del hombro derecho.
    :return: Una tupla con la posición (x, y) del hombro derecho o (-1, -1) si no se encuentra.
    """
    lintColumnas, lintFilas = pImagen.size
    for lintPosicionColumna in range(lintColumnas-1,-1,-1):
        for lintPosicionFila in range(lintFilas-1,-1,-1):
            if (not FUN_VALIDAR_COLOR(pImagen.getpixel((lintPosicionColumna, lintPosicionFila-1)))):
                return (lintPosicionColumna,lintPosicionFila)
    return (-1, -1)

def FUN_OBTENER_POSICION_CUERPO_IZQUIERDA(pImagen: Image.Image) -> tuple:
    """
    Obtiene la posición de la parte izquierda del cuerpo de una persona en una imagen.

    :parametro pImagen: Una imagen de la cual obtener la posición de la parte izquierda del cuerpo.
    :return: Una tupla con la posición (x, y) de la parte izquierda del cuerpo o (-1, -1) si no se encuentra.
    """
    lintColumnas, lintFilas = pImagen.size
    for lintPosicionColumna in range(lintColumnas):
        for lintPosicionFila in range(lintFilas-1,-1,-1):
            if FUN_VALIDAR_COLOR(pImagen.getpixel((lintPosicionColumna, lintPosicionFila))):
                return (lintPosicionColumna,lintPosicionFila)
    return (-1, -1)

def FUN_OBTENER_POSICION_CUERPO_DERECHA(pImagen: Image.Image) -> tuple:
    """
    Obtiene la posición de la parte derecha del cuerpo de una persona en una imagen.

    :parametro pImagen: Una imagen de la cual obtener la posición de la parte derecha del cuerpo.
    :return: Una tupla con la posición (x, y) de la parte derecha del cuerpo o (-1, -1) si no se encuentra.
    """
    lintColumnas, lintFilas = pImagen.size
    for lintPosicionFila in range(lintFilas-1, -1, -1):
        for lintPosicionColumna in range(lintColumnas-1, -1, -1):
            if FUN_VALIDAR_COLOR(pImagen.getpixel((lintPosicionColumna, lintPosicionFila))):
                return lintPosicionColumna, lintPosicionFila
    return (-1,-1)

def FUN_OBTENER_COLORES_HOMBRO_IZQUIERDO(pImagenSinFondo: Image.Image) -> list:
    """
    Obtiene una lista de colores del hombro izquierdo de una persona en una imagen sin fondo.

    :parametro pImagenSinFondo: Imagen de la persona sin fondo, de la cual se extraerán los colores del hombro izquierdo.
    :return: Una lista de tuplas que representan los colores de los pixeles en el área del hombro izquierdo.
    """
    llisPixelesPiel = []
    ltupPosicionHombro = FUN_OBTENER_POSICION_HOMBRO_IZQUIERDO(pImagenSinFondo)

    lintDimensionesCuadradoPixeles = 10

    for lintPosicionFila in range(ltupPosicionHombro[1], ltupPosicionHombro[1] + lintDimensionesCuadradoPixeles):
        for lintPosicionColumna in range(ltupPosicionHombro[0], ltupPosicionHombro[0] + lintDimensionesCuadradoPixeles):
            llisPixelesPiel.append(pImagenSinFondo.getpixel((lintPosicionColumna, lintPosicionFila)))
    
    return llisPixelesPiel

def FUN_OBTENER_COLOR_PROMEDIO(pColoresRGBA: list) -> tuple:
    """
    Calcula el color promedio de una lista de colores en formato RGBA.

    :parametro pColoresRGBA: lista de tuplas que representan colores en formato RGBA
    :return: Una tupla con los valores promedio de los componentes R, G, B y A
    """
    lintSumaR = 0
    lintSumaG = 0
    lintSumaB = 0
    lintSumaA = 0
    for lintPosicionColor in range(len(pColoresRGBA)):
        r, g, b, a = pColoresRGBA[lintPosicionColor]
        lintSumaR += r
        lintSumaG += g
        lintSumaB += b
        lintSumaA += a
    return (round(lintSumaR / len(pColoresRGBA)), 
            round(lintSumaG / len(pColoresRGBA)), 
            round(lintSumaB / len(pColoresRGBA)), 
            round(lintSumaA / len(pColoresRGBA)))

def FUN_VERIFICAR_COLOR_TRAJE_HOMBRO(pImagenSinFondo: Image.Image) -> bool:
    """
    Verifica si el color del traje en el hombro izquierdo de una persona coincide con un color predefinido.

    :parametro pImagenSinFondo: Imagen de la persona sin fondo, de la cual se obtendrá el color del hombro izquierdo.
    :return: True si el color coincide con los valores predefinidos, False en caso contrario.
    """
    return FUN_COMPARAR_COLOR(FUN_OBTENER_COLOR_HOMBRO_IZQUIERDO(pImagenSinFondo), -1, 110, False)

def FUN_OBTENER_COLOR_HOMBRO_IZQUIERDO(pImagenSinFondo: Image.Image) -> tuple:
    """
    Obtiene el color promedio del hombro izquierdo de una persona en una imagen sin fondo.

    :parametro pImagenSinFondo: Imagen de la persona sin fondo, de la cual se obtendrá el color promedio del hombro izquierdo.
    :return: Una tupla que representa el color promedio del hombro izquierdo.
    """
    llisColoresHombroIzquierdo = FUN_OBTENER_COLORES_HOMBRO_IZQUIERDO(pImagenSinFondo)
    ltupColorPromedio = FUN_OBTENER_COLOR_PROMEDIO(llisColoresHombroIzquierdo)
    return ltupColorPromedio

def FUN_OBTENER_POSICION_Y_CUERPO_SUPERIOR(pImagen: Image.Image) -> int:
    """
    Obtiene la posición de la fila superior del cuerpo de una persona en una imagen.

    :parametro pImagen: Imagen de la persona de la cual se obtendrá la posición de la fila superior del cuerpo.
    :return: El índice de la fila superior del cuerpo de la persona. Si no se encuentra, devuelve -1.
    """
    lintColumnas, lintFilas = pImagen.size
    for lintPosicionFila in range(lintFilas):
        for lintPosicionColumna in range(lintColumnas):
            if FUN_VALIDAR_COLOR(pImagen.getpixel((lintPosicionColumna, lintPosicionFila))):
                return lintPosicionFila
    return -1

def FUN_VALIDAR_POSTURA_CUERPO(pImagen: Image.Image) -> bool:
    """
    Valida la postura del cuerpo de una persona presente en una imagen de acuerdo a criterios predefinidos.

    :param pImagen: Imagen sin modificaciones en la cual se validará la postura del cuerpo.
    :return: True si la postura del cuerpo cumple con los criterios establecidos, False en caso contrario.
    """
    posicion_izquierda = FUN_OBTENER_POSICION_CUERPO_IZQUIERDA(pImagen)
    posicion_derecha = FUN_OBTENER_POSICION_CUERPO_DERECHA(pImagen)
    posicion_y_superior = FUN_OBTENER_POSICION_Y_CUERPO_SUPERIOR(pImagen)
    return posicion_izquierda == (0,424) and posicion_derecha == (374,424) and 10 <= posicion_y_superior <= 50