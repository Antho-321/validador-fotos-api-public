import os
import io
import numpy as np
from PIL import Image, ImageEnhance
from rembg import remove
from integridad import FUN_VALIDAR_INTEGRIDAD
from adicional import FUN_GUARDAR_IMAGEN
import cv2

def FUN_VALIDAR_POSTURA_CUERPO(pImagenOriginal: np.ndarray) -> bool:
    """
    Valida la postura del cuerpo de una persona presente en una imagen de acuerdo a criterios predefinidos.

    :parametro pImagenOriginal: Imagen sin modificaciones en la cual se validará la postura del cuerpo.
    :return: True si la postura del cuerpo es correcta, False en caso contrario.
    """
    lcv2ImagenSinFondo = FUN_OBTENER_IMAGEN_SIN_FONDO(pImagenOriginal)
    lintPosicionYSuperior = FUN_OBTENER_POSICION_Y_CUERPO_SUPERIOR(lcv2ImagenSinFondo)
    return FUN_VALIDAR_COLOR_CUERPO_IZQUIERDA(pImagenOriginal) and FUN_VALIDAR_COLOR_CUERPO_DERECHA(pImagenOriginal) and 8 <= lintPosicionYSuperior <= 50

def FUN_OBTENER_IMAGEN_SIN_FONDO(pImagenOriginal: np.ndarray) -> np.ndarray:
    """
    Obtiene una imagen sin fondo a partir de una imagen original.

    :parametro pImagenOriginal: Imagen original de la cual se eliminará el fondo.
    :return: La imagen resultante sin fondo. Si no se puede procesar, devuelve None.
    """
    return remove(pImagenOriginal)

def FUN_OBTENER_POSICION_Y_CUERPO_SUPERIOR(pImagenSinFondo: np.ndarray) -> int:
    """
    Obtiene la posición de la fila superior del cuerpo de una persona en una imagen sin fondo.

    :parametro pImagenSinFondo: Imagen de la persona sin fondo, de la cual se obtendrá la posición de la fila superior del cuerpo.
    :return: El índice de la fila superior del cuerpo de la persona. Si no se encuentra, devuelve -1.
    """
    lintFilas=pImagenSinFondo.shape[0]
    lintColumnas=pImagenSinFondo.shape[1]
    for lintPosicionFila in range(lintFilas):
        for lintPosicionColumna in range(lintColumnas):
            if FUN_VALIDAR_TRANSPARENCIA_DE_COLOR(pImagenSinFondo[lintPosicionFila,lintPosicionColumna]):
                return lintPosicionFila
    return -1

def FUN_VALIDAR_TRANSPARENCIA_DE_COLOR(pColor: tuple) -> bool:
    """
    Valida la transparencia de un color verificando el valor de su canal alfa

    :parametro pColor: tupla que representa un color en formato RGBA, donde pColor[3] es el canal alfa
    :return: True si el valor del canal alfa es mayor o igual a 248, False en caso contrario
    """
    lintTransparencia = pColor[3]
    return lintTransparencia >= 248

def FUN_VALIDAR_COLOR_CUERPO_IZQUIERDA(pImagenOriginal: np.ndarray) -> bool:
    """
    Valida el color del pixel inferior izquierdo de una imagen comparándolo con un valor específico

    :parametro pImagenOriginal: objeto de imagen PIL de la cual se obtendrá el color del píxel
    :return: True si el color del píxel coincide con el esperado, False en caso contrario
    """
    return FUN_COMPARAR_COLOR(pImagenOriginal[424,0], -1, 110, False)

def FUN_VALIDAR_COLOR_CUERPO_DERECHA(pImagenOriginal: np.ndarray) -> bool:
    """
    Valida el color del pixel inferior derecho de una imagen comparándolo con un valor específico

    :parametro pImagenOriginal: objeto de imagen PIL de la cual se obtendrá el color del píxel
    :return: True si el color del píxel coincide con el esperado, False en caso contrario
    """
    return FUN_COMPARAR_COLOR(pImagenOriginal[424,374],-1,110,False)

def FUN_VERIFICAR_COLOR_TRAJE_HOMBRO(pImagenSinFondo: np.ndarray) -> bool:
    """
    Verifica si el color del traje en el hombro izquierdo de una persona coincide con un color predefinido.

    :parametro pImagenSinFondo: Imagen de la persona sin fondo, de la cual se obtendrá el color del hombro izquierdo.
    :return: True si el color coincide con los valores predefinidos, False en caso contrario.
    """
    return FUN_COMPARAR_COLOR(FUN_OBTENER_COLOR_HOMBRO_IZQUIERDO(pImagenSinFondo), -1, 110, False)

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

def FUN_OBTENER_POSICION_HOMBRO_DERECHO(pImagenSinFondo: np.ndarray) -> tuple:
    """
    Obtiene la posición del hombro derecho de una persona en una imagen sin fondo.

    :parametro pImagenSinFondo: Una imagen sin fondo de la cual obtener la posición del hombro derecho.
    :return: Una tupla con la posición (x, y) del hombro derecho o (-1, -1) si no se encuentra.
    """
    lintFilas=pImagenSinFondo.shape[0]
    lintColumnas=pImagenSinFondo.shape[1]
    for lintPosicionColumna in range(lintColumnas-1, -1, -1):
        for lintPosicionFila in range(lintFilas):
            # if (FUN_VALIDAR_TRANSPARENCIA_DE_COLOR(pImagenSinFondo.getpixel((lintPosicionUltimaColumna-1,lintPosicionFila)))):
            #     return (lintPosicionUltimaColumna,lintPosicionFila)
            # print((lintPosicionColumna,lintPosicionFila))
            if (FUN_VALIDAR_TRANSPARENCIA_DE_COLOR(pImagenSinFondo[lintPosicionFila,lintPosicionColumna])):
                return (lintPosicionColumna,lintPosicionFila)
    return (-1,-1)

def FUN_OBTENER_COLOR_HOMBRO_IZQUIERDO(pImagenSinFondo: np.ndarray) -> tuple:
    """
    Obtiene el color promedio del hombro izquierdo de una persona en una imagen sin fondo.

    :parametro pImagenSinFondo: Imagen de la persona sin fondo, de la cual se obtendrá el color promedio del hombro izquierdo.
    :return: Una tupla que representa el color promedio del hombro izquierdo.
    """
    llisColoresHombroIzquierdo = FUN_OBTENER_COLORES_HOMBRO_IZQUIERDO(pImagenSinFondo)
    ltupColorPromedio = FUN_OBTENER_COLOR_PROMEDIO(llisColoresHombroIzquierdo)
    return ltupColorPromedio

def FUN_OBTENER_COLORES_HOMBRO_IZQUIERDO(pImagenSinFondo: np.ndarray) -> list:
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
            llisPixelesPiel.append(pImagenSinFondo[lintPosicionFila,lintPosicionColumna])
    
    return llisPixelesPiel

def FUN_OBTENER_POSICION_HOMBRO_IZQUIERDO(pImagenSinFondo: np.ndarray) -> tuple:
    """
    Obtiene la posición del hombro izquierdo de una persona en una imagen sin fondo

    :parametro pImagenSinFondo: objeto de imagen PIL sin fondo donde se buscará el hombro izquierdo
    :return: Una tupla con la posición (x, y) del hombro izquierdo, o (-1, -1) si no se encuentra
    """
    lintFilas = pImagenSinFondo.shape[0]
    lintColumnas = pImagenSinFondo.shape[1]
    for lintPosicionFila in range(lintFilas):
        for lintPosicionColumna in range(lintColumnas):
            # print((lintPosicionFila,lintPosicionColumna))
            if (FUN_VALIDAR_TRANSPARENCIA_DE_COLOR(pImagenSinFondo[lintPosicionColumna,lintPosicionFila])):
                return (lintPosicionFila,lintPosicionColumna)
    return (-1, -1)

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

def FUN_ENCONTRAR_VALOR_TRANSPARENCIA_MAXIMO(pImagenSinFondo: np.ndarray) -> int:
    """
    Encuentra el valor máximo de transparencia en la primera columna de una imagen sin fondo.

    :parametro pImagenSinFondo: objeto de imagen PIL que se va a examinar
    :return: El mayor valor de transparencia encontrado en la primera columna de la imagen
    """
    lintFilas = pImagenSinFondo.shape[0]
    lintColumnas = pImagenSinFondo.shape[1]
    lintMayorValorTransparencia = pImagenSinFondo[0][0][3]
    for lintPosicionFila in range(lintFilas):
        for lintPosicionColumna in range(lintColumnas):
            if pImagenSinFondo[lintPosicionFila][lintPosicionColumna][3]> lintMayorValorTransparencia:
                lintMayorValorTransparencia=pImagenSinFondo[lintPosicionFila][lintPosicionColumna][3]
    return lintMayorValorTransparencia

ruta_carpeta='validated_color'
image_files = os.listdir(ruta_carpeta)
valores_transparencia=[]
for image_file in image_files:
    ruta_imagen = os.path.join(ruta_carpeta, image_file)
    try:
        pImagenSinFondo = FUN_OBTENER_IMAGEN_SIN_FONDO(cv2.imread(ruta_imagen))
        valores_transparencia.append((FUN_ENCONTRAR_VALOR_TRANSPARENCIA_MAXIMO(pImagenSinFondo), ruta_imagen))
    except Exception as e:
        print((e,ruta_imagen))

# menor_valor_transparencia=valores_transparencia[0]
# for posicion in range(len(valores_transparencia)):
#     if valores_transparencia[posicion][0]<menor_valor_transparencia[0]:
#         menor_valor_transparencia=valores_transparencia[posicion]

# print(menor_valor_transparencia)