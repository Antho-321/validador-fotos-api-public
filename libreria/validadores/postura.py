import numpy
import mediapipe as mp
import cv2

def FUN_VALIDAR_POSTURA_CUERPO(pImagen: numpy.ndarray) -> bool:
    """
    Valida la postura del cuerpo de una persona presente en una imagen de acuerdo a criterios predefinidos.

    :parametro pImagenOriginal: Imagen sin modificaciones en la cual se validará la postura del cuerpo.
    :return: True si la postura del cuerpo es correcta, False en caso contrario.
    """
    try:
        lbooColorCuerpoIzquierda = FUN_VALIDAR_COLOR_CUERPO_IZQUIERDA(pImagen)
        lbooColorCuerpoDerecha = FUN_VALIDAR_COLOR_CUERPO_DERECHA(pImagen)
        lintPosicionYSuperior = FUN_OBTENER_POSICION_Y_CUERPO_SUPERIOR(pImagen)
        lbooPosicionCabeza = 8 <= lintPosicionYSuperior <= 50
        llisPosicionesHombros = FUN_OBTENER_POSICIONES_HOMBROS(pImagen)
        ltupPosicionHombroIzquierdo = llisPosicionesHombros[0]
        ltupPosicionHombroDerecho = llisPosicionesHombros[1]
        lbooInclinacionValida=abs(ltupPosicionHombroIzquierdo[1]-ltupPosicionHombroDerecho[1])<=34

        lObservaciones = ""
        lbooPosturaValida = True
        if not lbooInclinacionValida:
            lObservaciones += "Asegúrese de que su cuerpo esté recto\n"
            lbooPosturaValida = False
            # return {'valido': str(False)}, lObservaciones
        
        if not lbooColorCuerpoIzquierda:
            lObservaciones += "Asegúrese de que su cuerpo cubra el lado izquierdo de la fotografía\n"
            lbooPosturaValida = False
            # return {'valido': str(False)}, lObservaciones

        if not lbooColorCuerpoDerecha:
            lObservaciones += "Asegúrese de que su cuerpo cubra el lado derecho de la fotografía\n"
            lbooPosturaValida = False
            # return {'valido': str(False)}, lObservaciones
        
        if not lbooPosicionCabeza:
            if lintPosicionYSuperior < 8:
                lObservaciones += "Asegúrese de que el espacio en blanco sobre su cabeza no sea muy pequeño\n"
            else:
                lObservaciones += "Asegúrese de que el espacio en blanco sobre su cabeza no sea muy grande\n"
            lbooPosturaValida = False

        return {'valido': str(lbooPosturaValida)}, lObservaciones
    except Exception as e:
        return {
            'error': "Error al VALIDAR la postura en la imagen"+str(e),
            'valido': str(False)
        }, "Error al VALIDAR la postura en la imagen NORMAL"

def FUN_OBTENER_POSICION_Y_CUERPO_SUPERIOR(pImagen: numpy.ndarray) -> int:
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

def FUN_VALIDAR_COLOR_CUERPO_IZQUIERDA(pImagenOriginal: numpy.ndarray) -> bool:
    """
    Valida el color del pixel inferior izquierdo de una imagen comparándolo con un valor específico

    :parametro pImagenOriginal: objeto de imagen PIL de la cual se obtendrá el color del píxel
    :return: True si el color del píxel coincide con el esperado, False en caso contrario
    """
    return FUN_COMPARAR_COLOR(pImagenOriginal[424,0], -1, 110, False)

def FUN_VALIDAR_COLOR_CUERPO_DERECHA(pImagenOriginal: numpy.ndarray) -> bool:
    """
    Valida el color del pixel inferior derecho de una imagen comparándolo con un valor específico

    :parametro pImagenOriginal: objeto de imagen PIL de la cual se obtendrá el color del píxel
    :return: True si el color del píxel coincide con el esperado, False en caso contrario
    """
    return FUN_COMPARAR_COLOR(pImagenOriginal[424,374],-1,110,False)

def FUN_COMPARAR_COLOR(pColor: list, pTipoComparacion: int, pValorComparacion: int, pVerificarTransparencia: bool) -> bool:
    """
    Compara los valores de un color en rgb o rgba con un valor de comparación dado, según el tipo de comparación.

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

def FUN_OBTENER_POSICIONES_HOMBROS(pImagen: numpy.ndarray) -> list:
    """
    Obtiene las posiciones de los hombros de una persona en una imagen.

    :parametro pImagen: Imagen de la persona de la cual se obtendrán las posiciones de los hombros.
    :return: Una lista con las posiciones (x, y) de los hombros izquierdo y derecho. Si no se encuentran, devuelve una lista vacía.
    """
    lmodDetectorPostura = mp.solutions.pose
    lposPostura = lmodDetectorPostura.Pose(static_image_mode=True, min_detection_confidence=0.5)
    lintAlto, lintAncho, _ = pImagen.shape
    lnllResultados = lposPostura.process(cv2.cvtColor(pImagen, cv2.COLOR_BGR2RGB))
    llisPosiciones = []
    if lnllResultados.pose_landmarks:
        lnolHombroIzquierdo = lnllResultados.pose_landmarks.landmark[12]
        lnolHombroDerecho = lnllResultados.pose_landmarks.landmark[11]
        llisPosiciones.append((int(lnolHombroIzquierdo.x * lintAncho), int(lnolHombroIzquierdo.y * lintAlto)))
        llisPosiciones.append((int(lnolHombroDerecho.x * lintAncho), int(lnolHombroDerecho.y * lintAlto)))
    return llisPosiciones