import cv2
import numpy
from sklearn.cluster import KMeans
from collections import Counter
import mediapipe as mp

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

    return lColoresDominantes

def FUN_OBTENER_COLORES_HOMBRO(pImagen: numpy.ndarray, pPosicionHombro: tuple, pHombroIzquierdo: bool,pDimensionesCuadradoPixeles: int) -> list:
    """
    Obtiene los colores de una región del hombro de una persona en una imagen.

    :parametro pImagen: Imagen de la persona de la cual se obtendrán los colores del hombro.
    :parametro pPosicionHombro: Tupla que contiene la posición (fila, columna) del hombro en la imagen.
    :parametro pLadoIzquierdo: Booleano que indica si el hombro a analizar es el izquierdo (True) o el derecho (False).
    :return: Lista de colores (en formato RGB) presentes en la región del hombro especificada.
    """
    lndaImagenRGB = cv2.cvtColor(pImagen, cv2.COLOR_BGR2RGB)
    llisColoresHombro = []
    lfloSumaDimensiones = (pDimensionesCuadradoPixeles-1)/2

    if type(lfloSumaDimensiones)==float:
        ltupSuma=(int(lfloSumaDimensiones),int(lfloSumaDimensiones+1))
    else:
        ltupSuma=(lfloSumaDimensiones,lfloSumaDimensiones)

    for lintPosicionFila in range(pPosicionHombro[1] - (ltupSuma[1] * 2 - 1) * int(pHombroIzquierdo), pPosicionHombro[1] - (ltupSuma[1] * 2 - 1) * int(pHombroIzquierdo) + pDimensionesCuadradoPixeles):
        for lintPosicionColumna in range(pPosicionHombro[0] - ltupSuma[0], pPosicionHombro[0] - ltupSuma[0] + pDimensionesCuadradoPixeles):
            llisColoresHombro.append(lndaImagenRGB[lintPosicionFila, lintPosicionColumna])
    return llisColoresHombro

def FUN_OBTENER_ESQUINA_INFERIOR_DERECHA_AREA(pPosicionHombro: tuple, pHombroIzquierdo: bool) -> list:
    """
    Obtiene los colores de una región del hombro de una persona en una imagen.

    :parametro pImagen: Imagen de la persona de la cual se obtendrán los colores del hombro.
    :parametro pPosicionHombro: Tupla que contiene la posición (fila, columna) del hombro en la imagen.
    :parametro pLadoIzquierdo: Booleano que indica si el hombro a analizar es el izquierdo (True) o el derecho (False).
    :return: Lista de colores (en formato RGB) presentes en la región del hombro especificada.
    """
    lintSumaDimensiones = 9.5

    if type(lintSumaDimensiones)==float:
        ltupSuma=(int(lintSumaDimensiones),int(lintSumaDimensiones+1))
    else:
        ltupSuma=(lintSumaDimensiones,lintSumaDimensiones)

    lintDimensionesCuadradoPixeles = int((lintSumaDimensiones * 2) + 1)

    return (pPosicionHombro[0] - ltupSuma[0] + lintDimensionesCuadradoPixeles - 1,pPosicionHombro[1] - (ltupSuma[1] * 2) * int(pHombroIzquierdo) + lintDimensionesCuadradoPixeles - 1)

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

def FUN_OBTENER_NUMERO_COLORES_OSCUROS(pColores: numpy.ndarray):
    lintNumColoresOscuros = 0
    num_rows, _ = pColores.shape
    for i in range(num_rows):
        if FUN_COMPARAR_COLOR(pColores[i].tolist(), -1, 110, False):
            lintNumColoresOscuros += 1
    return lintNumColoresOscuros

def FUN_VALIDAR_COLOR_VESTIMENTA(pImagen: numpy.ndarray) -> bool:
    try:
        llisPosicionesHombros = FUN_OBTENER_POSICIONES_HOMBROS(pImagen)
        lintDimensionesCuadradoPixeles = 20

        ltupPosicionHombroDerecho = llisPosicionesHombros[1]
        llisColoresHombroDerecho = FUN_OBTENER_COLORES_HOMBRO(pImagen, ltupPosicionHombroDerecho, False,lintDimensionesCuadradoPixeles)
        lndaImagenAreaHombroDerecho = numpy.zeros((int(lintDimensionesCuadradoPixeles), int(lintDimensionesCuadradoPixeles), 3), dtype=numpy.uint8)
        for i in range(int(lintDimensionesCuadradoPixeles)):
            for j in range(int(lintDimensionesCuadradoPixeles)):
                lndaColorPixelHombroDerecho = llisColoresHombroDerecho[i * int(lintDimensionesCuadradoPixeles) + j] if i * int(lintDimensionesCuadradoPixeles) + j < len(llisColoresHombroDerecho) else [0, 0, 0]
                lndaImagenAreaHombroDerecho[i, j] = lndaColorPixelHombroDerecho
        lndaColoresDominantesHombroDerecho=FUN_OBTENER_COLORES_DOMINANTES(lndaImagenAreaHombroDerecho)

        ltupPosicionHombroIzquierdo = llisPosicionesHombros[0]
        llisColoresHombroIzquierdo = FUN_OBTENER_COLORES_HOMBRO(pImagen, ltupPosicionHombroIzquierdo, True,lintDimensionesCuadradoPixeles)
        lndaImagenAreaHombroIzquierdo = numpy.zeros((int(lintDimensionesCuadradoPixeles), int(lintDimensionesCuadradoPixeles), 3), dtype=numpy.uint8)
        for i in range(int(lintDimensionesCuadradoPixeles)):
            for j in range(int(lintDimensionesCuadradoPixeles)):
                lndaColorPixelHombroDerecho = llisColoresHombroIzquierdo[i * int(lintDimensionesCuadradoPixeles) + j] if i * int(lintDimensionesCuadradoPixeles) + j < len(llisColoresHombroIzquierdo) else [0, 0, 0]
                lndaImagenAreaHombroIzquierdo[i, j] = lndaColorPixelHombroDerecho
        lndaColoresDominantesHombroIzquierdo=FUN_OBTENER_COLORES_DOMINANTES(lndaImagenAreaHombroIzquierdo)

        lbooColorValidoHombroDerecho= FUN_OBTENER_NUMERO_COLORES_OSCUROS(lndaColoresDominantesHombroDerecho)>=4
        lbooColorValidoHombroIzquierdo= FUN_OBTENER_NUMERO_COLORES_OSCUROS(lndaColoresDominantesHombroIzquierdo)>=4
        # return lbooColorValidoHombroDerecho and lbooColorValidoHombroIzquierdo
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

# ruta_imagen='validated_color/1754232070.jpg'
# pImagen=cv2.imread(ruta_imagen)
# print(FUN_VALIDAR_COLOR_VESTIMENTA(pImagen))