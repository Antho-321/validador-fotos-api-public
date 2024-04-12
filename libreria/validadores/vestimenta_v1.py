import numpy
import mediapipe as mp
import cv2

def FUN_VALIDAR_COLOR_VESTIMENTA(pImagen: numpy.ndarray) -> bool:
    """
    Valida si los colores de la vestimenta de una persona en las posiciones de los hombros son aceptables.

    :parametro pImagen: Imagen de la persona de la cual se validarán los colores de la vestimenta.
    :return: True si los colores de ambos hombros son válidos, False en caso contrario.
    """
    try:
        llisPosicionesHombros = FUN_OBTENER_POSICIONES_HOMBROS(pImagen)
        ltupPosicionHombroIzquierdo = llisPosicionesHombros[0]
        ltupPosicionHombroDerecho = llisPosicionesHombros[1]
        llisColoresHombroIzquierdo = FUN_OBTENER_COLORES_HOMBRO(pImagen, ltupPosicionHombroIzquierdo, True)
        llisColoresHombroDerecho = FUN_OBTENER_COLORES_HOMBRO(pImagen, ltupPosicionHombroDerecho, False)
        lbooColorValidoHombroIzquierdo = FUN_COMPARAR_COLOR(FUN_OBTENER_COLOR_PROMEDIO(llisColoresHombroIzquierdo), -1, 110, False)
        lbooColorValidoHombroDerecho = FUN_COMPARAR_COLOR(FUN_OBTENER_COLOR_PROMEDIO(llisColoresHombroDerecho), -1, 110, False)

        print(f"POSICION HOMBROS: {llisPosicionesHombros}")
        print(f"COLOR IZQUIERDO: {FUN_OBTENER_COLOR_PROMEDIO(llisColoresHombroIzquierdo)}")
        print(f"COLOR DERECHO: {FUN_OBTENER_COLOR_PROMEDIO(llisColoresHombroDerecho)}")

        if not lbooColorValidoHombroIzquierdo or not lbooColorValidoHombroDerecho:
            return {
                'observaciones': "Asegúrese de que toda su vestimenta sea oscura y cubra sus hombros",
                'valido': str(False)
            }
        return {
            'valido': str(True)
        }  
    except:
        return {
            'error': "Error al VALIDAR la vestimenta en la imagen",
            'valido': str(False)
        }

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

def FUN_OBTENER_COLORES_HOMBRO(pImagen: numpy.ndarray, pPosicionHombro: tuple, pHombroIzquierdo: bool) -> list:
    """
    Obtiene los colores de una región del hombro de una persona en una imagen.

    :parametro pImagen: Imagen de la persona de la cual se obtendrán los colores del hombro.
    :parametro pPosicionHombro: Tupla que contiene la posición (fila, columna) del hombro en la imagen.
    :parametro pLadoIzquierdo: Booleano que indica si el hombro a analizar es el izquierdo (True) o el derecho (False).
    :return: Lista de colores (en formato RGB) presentes en la región del hombro especificada.
    """
    lndaImagenRGB = cv2.cvtColor(pImagen, cv2.COLOR_BGR2RGB)
    llisColoresHombro = []
    lintSumaDimensiones = 2
    lintDimensionesCuadradoPixeles = (lintSumaDimensiones * 2) + 1
    for lintPosicionFila in range(pPosicionHombro[1] - (lintSumaDimensiones * 2) * int(pHombroIzquierdo), pPosicionHombro[1] - (lintSumaDimensiones * 2) * int(pHombroIzquierdo) + lintDimensionesCuadradoPixeles):
        for lintPosicionColumna in range(pPosicionHombro[0] - lintSumaDimensiones, pPosicionHombro[0] - lintSumaDimensiones + lintDimensionesCuadradoPixeles):
            llisColoresHombro.append(lndaImagenRGB[lintPosicionFila, lintPosicionColumna])
    return llisColoresHombro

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

def FUN_OBTENER_COLOR_PROMEDIO(pColoresRGB: list) -> tuple:
    """
    Calcula el color promedio de una lista de colores en formato RGB.

    :parametro pColoresRGB: lista de tuplas que representan colores en formato RGB
    :return: Una tupla con los valores promedio de los componentes R, G, B
    """
    lintSumaR = 0
    lintSumaG = 0
    lintSumaB = 0
    for lintPosicionColor in range(len(pColoresRGB)):
        r, g, b = pColoresRGB[lintPosicionColor]
        lintSumaR += r
        lintSumaG += g
        lintSumaB += b
    return (round(lintSumaR / len(pColoresRGB)), 
            round(lintSumaG / len(pColoresRGB)), 
            round(lintSumaB / len(pColoresRGB)))

ruta_imagen='validated_color/1754232070.jpg'
print(FUN_VALIDAR_COLOR_VESTIMENTA(cv2.imread(ruta_imagen)))