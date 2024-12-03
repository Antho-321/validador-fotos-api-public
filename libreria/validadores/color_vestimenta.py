import cv2
import numpy
from sklearn.cluster import KMeans
from collections import Counter
import mediapipe as mp

import traceback

import os
import pandas as pd
import warnings
import time
warnings.filterwarnings("ignore")

def FUN_VALIDAR_COLOR_VESTIMENTA(pImagen: numpy.ndarray) -> bool:
    """
    Valida si la vestimenta de una persona en una imagen es de color oscuro y cubre los hombros.

    :param pImagen: Imagen de entrada en formato numpy.ndarray.
    :return: Diccionario con clave 'valido' que contiene un string 'True' o 'False' y una cadena de observaciones.
    """
    try:
        llisPosicionesHombros = FUN_OBTENER_POSICIONES_HOMBROS(pImagen)
        lintColumnasAreaHombros = 20
        lintAltoImagen = pImagen.shape[0]

        ltupPosicionHombroDerecho = llisPosicionesHombros[1]
        ltupPosicionHombroIzquierdo = llisPosicionesHombros[0]
        lintPosicionFilaTope = ltupPosicionHombroDerecho[0] - (int(lintColumnasAreaHombros / 2) - 1)

        lndaImagenAreaHombroDerecho = FUN_PROCESAR_COLORES_HOMBRO(pImagen, ltupPosicionHombroDerecho, False, lintColumnasAreaHombros, lintAltoImagen, lintPosicionFilaTope)
        lndaImagenAreaHombroIzquierdo = FUN_PROCESAR_COLORES_HOMBRO(pImagen, ltupPosicionHombroIzquierdo, True, lintColumnasAreaHombros, lintAltoImagen, lintPosicionFilaTope)
        try:
            homogeneidad_hombro_derecho = calcular_homogeneidad_color(lndaImagenAreaHombroDerecho)
            homogeneidad_hombro_izquierdo = calcular_homogeneidad_color(lndaImagenAreaHombroIzquierdo)
        except Exception as e:
            homogeneidad_hombro_derecho=e
            homogeneidad_hombro_izquierdo=e
        lObservaciones = homogeneidad_hombro_derecho, homogeneidad_hombro_izquierdo

        # lndaColoresDominantesHombroDerecho = FUN_OBTENER_COLORES_DOMINANTES(lndaImagenAreaHombroDerecho)
        # lndaColoresDominantesHombroIzquierdo = FUN_OBTENER_COLORES_DOMINANTES(lndaImagenAreaHombroIzquierdo)

        # lbooColorValidoHombroDerecho = FUN_OBTENER_NUMERO_COLORES_OSCUROS(lndaColoresDominantesHombroDerecho) >= 4
        # lbooColorValidoHombroIzquierdo = FUN_OBTENER_NUMERO_COLORES_OSCUROS(lndaColoresDominantesHombroIzquierdo) >= 4

        # # lObservaciones = ""
        lbooColorVestimentaBalido = True 

        # if not lbooColorValidoHombroIzquierdo or not lbooColorValidoHombroDerecho:
        #     lbooColorVestimentaBalido = False 
        #     # lObservaciones = "Asegúrese de que toda su vestimenta sea oscura y cubra sus hombros.\n"
        
        return {'valido': str(lbooColorVestimentaBalido)}, lObservaciones

    except:
        return {
            'error': "Error al VALIDAR el color de la vestimenta en la imagen",
            'valido': str(False)
        }, "Error en la validación de la vestimenta"

def FUN_PROCESAR_COLORES_HOMBRO(pImagen, ltupPosicionHombro, lbooEsIzquierdo, lintColumnasAreaHombros, lintAltoImagen, lintPosicionFilaTope):
    """
    Procesa los colores del área alrededor de un hombro en la imagen.

    :param pImagen: Imagen de entrada en formato numpy.ndarray.
    :param ltupPosicionHombro: Tupla con la posición (x, y) del hombro en la imagen.
    :param lbooEsIzquierdo: Booleano que indica si el hombro es el izquierdo (True) o el derecho (False).
    :param lintColumnasAreaHombros: Número de columnas que define el área alrededor del hombro.
    :param lintAltoImagen: Alto de la imagen.
    :param lintPosicionFilaTope: Fila superior del área a procesar.
    :return: Un array numpy con los colores procesados del área del hombro.
    """
    llisColoresHombro = FUN_OBTENER_COLORES_HOMBRO(pImagen, ltupPosicionHombro, lbooEsIzquierdo, lintColumnasAreaHombros)
    lndaImagenAreaHombro = numpy.zeros((int(lintColumnasAreaHombros), int(lintColumnasAreaHombros), 3), dtype=numpy.uint8)
    
    for lintPosicionFila in range(min(int(lintAltoImagen - lintPosicionFilaTope), int(lintColumnasAreaHombros))):
        for lintPosicionColumna in range(int(lintColumnasAreaHombros)):
            indice = lintPosicionFila * int(lintColumnasAreaHombros) + lintPosicionColumna
            lndaColorPixelHombro = llisColoresHombro[indice] if indice < len(llisColoresHombro) else [0, 0, 0]
            lndaImagenAreaHombro[lintPosicionFila, lintPosicionColumna] = lndaColorPixelHombro
    
    return lndaImagenAreaHombro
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

def FUN_OBTENER_COLORES_HOMBRO(pImagen: numpy.ndarray, pPosicionHombro: tuple, pHombroIzquierdo: bool, pAnchoAreaHombro: int) -> list:
    """
    Obtiene los colores de una región del hombro de una persona en una imagen.
    :parametro pImagen: Imagen de la persona de la cual se obtendrán los colores del hombro.
    :parametro pPosicionHombro: Tupla que contiene la posición (fila, columna) del hombro en la imagen.
    :parametro pHombroIzquierdo: Booleano que indica si el hombro a analizar es el izquierdo (True) o el derecho (False).
    :parametro pAnchoAreaHombro: Ancho del área alrededor del hombro a analizar.
    :return: Lista de colores (en formato RGB) presentes en la región del hombro especificada.
    """
    lndaImagenRGB = cv2.cvtColor(pImagen, cv2.COLOR_BGR2RGB)
    lintAltoImagen, lintAnchoImagen = lndaImagenRGB.shape[:2]
    llisColoresHombro = []

    lintDivisionAnchoAreaHombro = pAnchoAreaHombro // 2

    # Cálculo de los límites de columna
    if pHombroIzquierdo:
        lintColumnaInicio = max(0, pPosicionHombro[1] - (pAnchoAreaHombro - 1))
        lintColumnaFin = min(lintAnchoImagen, pPosicionHombro[1] + 1)
    else:
        lintColumnaInicio = max(0, pPosicionHombro[1])
        lintColumnaFin = min(lintAnchoImagen, pPosicionHombro[1] + pAnchoAreaHombro)

    # Cálculo de los límites de fila
    lintFilaInicio = max(0, pPosicionHombro[0] - lintDivisionAnchoAreaHombro)
    lintFilaFin = min(lintAltoImagen, pPosicionHombro[0] + lintDivisionAnchoAreaHombro + 1)

    contador=0

    for lintPosicionColumna in range(lintColumnaInicio, lintColumnaFin):
        for lintPosicionFila in range(lintFilaInicio, lintFilaFin):
            if pHombroIzquierdo:
                llisColoresHombro.append(lndaImagenRGB[lintPosicionColumna, lintPosicionFila].tolist())
            else:
                llisColoresHombro.append(lndaImagenRGB[lintPosicionFila, lintPosicionColumna].tolist())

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

def calcular_homogeneidad_color(lndaImagenAreaHombroDerecho: numpy.ndarray) -> bool:
    """
    Verifica si todos los colores en una subimagen son iguales.
    
    :param lndaImagenAreaHombroDerecho: Subimagen del área del hombro derecho en formato numpy.ndarray (BGR).
    :return: True si todos los colores son iguales, False si hay algún color diferente.
    """
    # Convertimos la subimagen a un array de colores únicos
    colores_unicos = numpy.unique(lndaImagenAreaHombroDerecho.reshape(-1, lndaImagenAreaHombroDerecho.shape[2]), axis=0)
    
    # Si hay más de un color único, los colores no son homogéneos
    return len(colores_unicos) == 1

def FUN_OBTENER_NUMERO_COLORES_OSCUROS(pColores: numpy.ndarray) -> int:
    """
    Obtiene el número de colores oscuros en un array de colores.

    :param pColores: Array numpy de colores en formato RGB.
    :return: Número de colores oscuros en el array.
    """
    lintNumColoresOscuros = 0
    num_rows, _ = pColores.shape
    for i in range(num_rows):
        if FUN_COMPARAR_COLOR(pColores[i].tolist(), -1, 110, False):
            lintNumColoresOscuros += 1
    return lintNumColoresOscuros

def FUN_VALIDAR_INTEGRIDAD(pImagen: cv2) -> bool:
    """
    Valida la integridad de una imagen intentando redimensionarla

    :param pImagen: objeto de imagen OpenCV que se va a validar
    :return: True si la imagen se redimensiona correctamente, False si ocurre una excepción
    """
    try:
        cv2.resize(pImagen, (150, 150))
        return True
    except:
        return False

def exportar_a_excel(datos,directory):
    xlsx_files = [f for f in os.listdir(directory) if os.path.isfile(os.path.join(directory, f)) and f.endswith('.xlsx')]
    id = len(xlsx_files)+1
    df = pd.DataFrame(datos)
    df.to_excel(directory+f'/validacion{id}.xlsx', index=False)

ruta_carpeta_imagenes="/home/antho/Descargas/validated_color"
ruta_carpeta_excel="/home/antho/Descargas/excel_validated_color"
image_files = os.listdir(ruta_carpeta_imagenes)

rutas_img = []
hombro_derecho=[]
hombro_izquierdo=[]
contador = 0  # Contador para las imágenes procesadas

for image_file in image_files:
    ruta_imagen = os.path.join('../validated_color/', image_file)
    hyperlink = f'=HYPERLINK("{ruta_imagen}", "{image_file}")'
    ruta_imagen = os.path.join(ruta_carpeta_imagenes, image_file)
    imagen = cv2.imread(ruta_imagen)
    if FUN_VALIDAR_INTEGRIDAD(imagen):
        rutas_img.append(hyperlink)
        _, observaciones = FUN_VALIDAR_COLOR_VESTIMENTA(imagen)
        hombro_derecho.append(observaciones[0])
        hombro_izquierdo.append(observaciones[1])

    contador += 1  # Incrementa el contador después de procesar una imagen

    if contador % 3 == 0:
        segundos = 120
        print(f"Esperando {segundos} segundos después de procesar {contador} imágenes...")
        time.sleep(segundos)

# PARA LAS IMAGENES VALIDAS:
        
arreglo = [
    ['Ruta', rutas_img],
    ['Homogeneidad_hombro_derecho', hombro_derecho],
    ['Homogeneidad_hombro_izquierdo', hombro_izquierdo]
]

datos = {item[0]: item[1] for item in arreglo}

exportar_a_excel(datos,ruta_carpeta_excel)

# # Cargar la imagen de prueba
# ruta_imagen = '/home/antho/Descargas/validated_color/1050437043.jpg'
# imagen = cv2.imread(ruta_imagen)

# # Asegurarse de que la imagen fue cargada correctamente
# if imagen is None:
#     print("Error: No se pudo cargar la imagen.")
# else:
#     # Validar la vestimenta
#     _, observaciones = FUN_VALIDAR_COLOR_VESTIMENTA(imagen)
#     print("Observaciones:", observaciones)