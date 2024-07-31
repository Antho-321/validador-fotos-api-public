import requests
import cv2
import numpy as np
import os
from urllib.parse import unquote
from dotenv import load_dotenv

load_dotenv()

def FUN_VALIDAR_POSTURA_CUERPO_MICROSOFT(pImagenOriginal: np.ndarray) -> bool:
    """
    Valida la postura del cuerpo de una persona presente en una imagen de acuerdo a criterios predefinidos.

    :parametro pImagenOriginal: Imagen sin modificaciones en la cual se validará la postura del cuerpo.
    :return: True si la postura del cuerpo es correcta, False en caso contrario.
    """
    try:
        lcv2ImagenSinFondo = FUN_OBTENER_IMAGEN_SIN_FONDO(pImagenOriginal)

        lbooColorCuerpoIzquierda = FUN_VALIDAR_COLOR_CUERPO_IZQUIERDA(lcv2ImagenSinFondo)
        lbooColorCuerpoDerecha = FUN_VALIDAR_COLOR_CUERPO_DERECHA(lcv2ImagenSinFondo)
        lintPosicionYSuperior = FUN_OBTENER_POSICION_Y_CUERPO_SUPERIOR(lcv2ImagenSinFondo)
        lbooPosicionCabeza = 8 <= lintPosicionYSuperior <= 55
        
        lObservaciones = ""
        lbooPosturaValida = True
        
        if not lbooColorCuerpoIzquierda:
            lObservaciones += "Asegúrese de que su cuerpo cubra el lado izquierdo de la fotografía\n"
            lbooPosturaValida = False
            # return {'valido': str(False)}, lObservaciones

        if not lbooColorCuerpoDerecha:
            lObservaciones += "Asegúrese de que su cuerpo cubra el lado derecho de la fotografía\n"
            lbooPosturaValida = False
            # return {'valido': str(False)}, lObservaciones
        
        if not lbooPosicionCabeza:
            lbooPosturaValida = False
            if lintPosicionYSuperior < 8:
                lObservaciones += "Asegurese de que el espacio en blanco sobre su cabeza no sea muy pequeño\n"
            else:
                lObservaciones += "Asegurese de que el espacio en blanco sobre su cabeza no sea muy grande\n"
                
            # return {'valido': str(False)}, lObservaciones
        print(lObservaciones)
        lbooPosturaValida = str(lbooPosturaValida)
        return {'valido': lbooPosturaValida}, lObservaciones

    except Exception as e:
        return {
            'valido': str(False)
        }, "Error en valdiar postura MCRSFT"

def FUN_OBTENER_IMAGEN_SIN_FONDO(pImagenOriginal: np.ndarray) -> np.ndarray:
    """
    Obtiene una imagen sin fondo a partir de una imagen sin modificaciones.

    :parametro pImagenOriginal: Imagen original de la cual se eliminará el fondo.
    :return: La imagen resultante sin fondo. Si no se puede procesar, devuelve None.
    """
    _, datos_img_codificados = cv2.imencode('.jpg', pImagenOriginal)
    bytes_datos_img = datos_img_codificados.tobytes()

    respuesta = requests.post(unquote(os.getenv('MICROSOFTURL')),
                              data=bytes_datos_img,
                              headers={'Content-type': 'application/octet-stream',
                                       'Ocp-Apim-Subscription-Key': os.getenv('MICROSOFTKEY')})

    arreglo_img = np.frombuffer(respuesta.content, dtype=np.uint8)

    img_decodificada = cv2.imdecode(arreglo_img, cv2.IMREAD_UNCHANGED)

    return img_decodificada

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
                print(f"FILA: {lintPosicionFila}; COLUMNA: {lintPosicionColumna}")
                return lintPosicionFila
    return -1

def FUN_VALIDAR_TRANSPARENCIA_DE_COLOR(pColor: tuple) -> bool:
    """
    Valida la transparencia de un color verificando el valor de su canal alfa

    :parametro pColor: tupla que representa un color en formato RGBA, donde pColor[3] es el canal alfa
    :return: True si el valor del canal alfa es igual a 255, False en caso contrario
    """
    lintTransparencia = pColor[3]
    return lintTransparencia >= 199

def FUN_VALIDAR_COLOR_CUERPO_IZQUIERDA(pImagenSinFondo: np.ndarray) -> bool:
    """
    Valida la transparencia del pixel inferior izquierdo de una imagen

    :parametro pImagenOriginal: objeto de imagen cv2 de la cual se obtendrá el color del píxel
    :return: True si el color del píxel coincide con el esperado, False en caso contrario
    """
    return FUN_VALIDAR_TRANSPARENCIA_DE_COLOR(pImagenSinFondo[424,0])

def FUN_VALIDAR_COLOR_CUERPO_DERECHA(pImagenSinFondo: np.ndarray) -> bool:
    """
    Valida la transparencia del pixel inferior derecho de una imagen

    :parametro pImagenOriginal: objeto de imagen cv2 de la cual se obtendrá el color del píxel
    :return: True si el color del píxel coincide con el esperado, False en caso contrario
    """
    return FUN_VALIDAR_TRANSPARENCIA_DE_COLOR(pImagenSinFondo[424,374])