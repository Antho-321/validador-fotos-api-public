import numpy as np
import mediapipe as mp
import cv2

def FUN_VALIDAR_POSTURA_CUERPO(pImagenOriginal: np.ndarray) -> bool:
    """
    Valida la postura del cuerpo de una persona presente en una imagen de acuerdo a criterios predefinidos.

    :parametro pImagenOriginal: Imagen sin modificaciones en la cual se validará la postura del cuerpo.
    :return: True si la postura del cuerpo es correcta, False en caso contrario.
    """
    try:
        lbooColorCuerpoIzquierda = FUN_VALIDAR_COLOR_CUERPO_IZQUIERDA(pImagenOriginal)
        lbooColorCuerpoDerecha = FUN_VALIDAR_COLOR_CUERPO_DERECHA(pImagenOriginal)
        lintPosicionYSuperior = FUN_OBTENER_POSICION_Y_CUERPO_SUPERIOR(pImagenOriginal)
        lbooPosicionCabeza = 8 <= lintPosicionYSuperior <= 50

        if not lbooColorCuerpoIzquierda:
            return {
                'observaciones': "Asegurese de que su cuerpo cubra el lado izquierdo de la fotografía",
                'valido': str(False)
            }
        if not lbooColorCuerpoDerecha:
            return {
                'observaciones': "Asegurese de que su cuerpo cubra el lado derecho de la fotografía",
                'valido': str(False)
            }
        if not lbooPosicionCabeza:
            return {
                'observaciones': "Asegurese de que haya un espacio blanco sobre su cabeza",
                'valido': str(False)
            }

        return {
            'valido': str(True)
        }
    except:
        return {
            'error': "Error al VALIDAR la postura en la imagen",
            'valido': str(False)
        }

def FUN_OBTENER_POSICION_Y_CUERPO_SUPERIOR(pImagen: np.ndarray) -> int:
    """
    Obtiene la posición de la fila superior del cuerpo de una persona en una imagen.

    :parametro pImagen: Imagen de la persona de la cual se obtendrá la posición de la fila superior del cuerpo.
    :return: El índice de la fila superior del cuerpo de la persona. Si no se encuentra, devuelve -1.
    """
    lintFilas=pImagen.shape[0]
    lintColumnas=pImagen.shape[1]
    for lintPosicionFila in range(lintFilas):
        for lintPosicionColumna in range(lintColumnas):
            if FUN_VALIDAR_COLOR(pImagen[lintPosicionFila,lintPosicionColumna]):
                return lintPosicionFila
    return -1

def FUN_VALIDAR_COLOR(pColor: tuple) -> bool:
    """
    Valida si un color está dentro de un rango específico

    :parametro pColor: tupla que representa un color (R, G, B, A)
    :return: True si el color está dentro del rango, False en caso contrario
    """
    return FUN_COMPARAR_COLOR(pColor, -1, 240, True)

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

def FUN_OBTENER_POSICIONES_HOMBROS(pImagenOriginal: np.ndarray) -> list:

    lmodDetectorPostura = mp.solutions.pose
    lposPostura = lmodDetectorPostura.Pose(static_image_mode=True, min_detection_confidence=0.5)
    lintAlto, lintAncho, _ = pImagenOriginal.shape
    lnllResultados = lposPostura.process(cv2.cvtColor(pImagenOriginal, cv2.COLOR_BGR2RGB))
    llisPosiciones = []

    if lnllResultados.pose_landmarks:
        lnolHombroIzquierdo = lnllResultados.pose_landmarks.landmark[12]
        lnolHombroDerecho = lnllResultados.pose_landmarks.landmark[11]
        llisPosiciones.append((int(lnolHombroIzquierdo.x * lintAncho), int(lnolHombroIzquierdo.y * lintAlto)))
        llisPosiciones.append((int(lnolHombroDerecho.x * lintAncho), int(lnolHombroDerecho.y * lintAlto)))

    return llisPosiciones

def FUN_VERIFICAR_COLOR_TRAJE_HOMBRO(pImagenSinFondo: np.ndarray,pPosicionHombro) -> bool:
    """
    Verifica si el color del traje en el hombro izquierdo de una persona coincide con un color predefinido.

    :parametro pImagenSinFondo: Imagen de la persona sin fondo, de la cual se obtendrá el color del hombro izquierdo.
    :return: True si el color coincide con los valores predefinidos, False en caso contrario.
    """
    return FUN_COMPARAR_COLOR(FUN_OBTENER_COLOR_HOMBRO(pImagenSinFondo,pPosicionHombro), -1, 110, False)

def FUN_OBTENER_COLOR_HOMBRO(pImagenSinFondo: np.ndarray,pPosicionHombro) -> tuple:
    """
    Obtiene el color promedio del hombro izquierdo de una persona en una imagen sin fondo.

    :parametro pImagenSinFondo: Imagen de la persona sin fondo, de la cual se obtendrá el color promedio del hombro izquierdo.
    :return: Una tupla que representa el color promedio del hombro izquierdo.
    """
    llisColoresHombroIzquierdo = FUN_OBTENER_COLORES_HOMBRO(pImagenSinFondo,pPosicionHombro)
    ltupColorPromedio = FUN_OBTENER_COLOR_PROMEDIO(llisColoresHombroIzquierdo)
    return ltupColorPromedio

def FUN_OBTENER_COLORES_HOMBRO(pImagenSinFondo: np.ndarray,ltupPosicionHombro) -> list:
    """
    Obtiene una lista de colores del hombro izquierdo de una persona en una imagen sin fondo.

    :parametro pImagenSinFondo: Imagen de la persona sin fondo, de la cual se extraerán los colores del hombro izquierdo.
    :return: Una lista de tuplas que representan los colores de los pixeles en el área del hombro izquierdo.
    """
    llisPixelesPiel = []

    lintDimensionesCuadradoPixeles = 10

    for lintPosicionFila in range(ltupPosicionHombro[1], ltupPosicionHombro[1] + lintDimensionesCuadradoPixeles):
        for lintPosicionColumna in range(ltupPosicionHombro[0], ltupPosicionHombro[0] + lintDimensionesCuadradoPixeles):
            llisPixelesPiel.append(pImagenSinFondo[lintPosicionFila,lintPosicionColumna])
    
    return llisPixelesPiel