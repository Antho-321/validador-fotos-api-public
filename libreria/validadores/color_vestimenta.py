import cv2
import numpy
from sklearn.cluster import KMeans
import mediapipe as mp
import traceback
import warnings
import traceback
import ast
from libreria.validadores.postura_cuerpo import FUN_OBTENER_POSICIONES_HOMBROS
# import time
# import os
# import pandas as pd
warnings.filterwarnings("ignore")
from mediapipe.tasks.python import BaseOptions
base_options = BaseOptions(delegate=BaseOptions.Delegate.GPU)

def FUN_VALIDAR_COLOR_VESTIMENTA(pImagen: numpy.ndarray) -> bool:
    """
    Valida si la vestimenta de una persona en una imagen es de color oscuro y cubre los hombros.
    Se utiliza procesamiento en GPU (cv2.cuda) para acelerar algunas operaciones.

    :param pImagen: Imagen de entrada en formato numpy.ndarray.
    :return: Diccionario con clave 'valido' que contiene un string 'True' o 'False' y una cadena de observaciones.
    """
    try:
        llisPosicionesHombros = FUN_OBTENER_POSICIONES_HOMBROS(pImagen)
        lintColumnasAreaHombros = 35

        if len(llisPosicionesHombros) < 2:
            return {'valido': 'False'}, "No se encontraron ambos hombros"

        ltupPosicionHombroDerecho = llisPosicionesHombros[1]
        ltupPosicionHombroIzquierdo = llisPosicionesHombros[0]

        llisColoresHombroDerecho = FUN_OBTENER_COLORES_HOMBRO(pImagen, ltupPosicionHombroDerecho, False, lintColumnasAreaHombros)
        llisColoresHombroIzquierdo = FUN_OBTENER_COLORES_HOMBRO(pImagen, ltupPosicionHombroIzquierdo, True, lintColumnasAreaHombros)

        hombro_derecho_homogeneo = FUN_CALCULAR_HOMOGENEIDAD_COLOR(llisColoresHombroDerecho)
        hombro_izquierdo_homogeneo = FUN_CALCULAR_HOMOGENEIDAD_COLOR(llisColoresHombroIzquierdo)

        llisColoresDominantesHombroDerecho = FUN_OBTENER_COLORES_DOMINANTES(llisColoresHombroDerecho)
        llisColoresDominantesHombroIzquierdo = FUN_OBTENER_COLORES_DOMINANTES(llisColoresHombroIzquierdo)

        lbooColorValidoHombroDerecho = FUN_COMPARAR_COLOR(llisColoresDominantesHombroDerecho[0], -1, 110, False)
        lbooColorValidoHombroIzquierdo = FUN_COMPARAR_COLOR(llisColoresDominantesHombroIzquierdo[0], -1, 110, False)

        lbooEspacioBlancoHombroDerecho=FUN_VALIDAR_ESPACIO_BLANCO_HOMBRO(pImagen,ltupPosicionHombroDerecho, False)
        lbooEspacioBlancoHombroIzquierdo=FUN_VALIDAR_ESPACIO_BLANCO_HOMBRO(pImagen,ltupPosicionHombroIzquierdo, True)

        lObservaciones = ""
        lbooColorValidoVestimenta = True

        if lbooEspacioBlancoHombroDerecho or lbooEspacioBlancoHombroIzquierdo:
            lObservaciones += "Verifique que no haya espacios en blanco cerca de sus hombros.\n"
            lbooColorValidoVestimenta = False
        
        if not (lbooColorValidoHombroIzquierdo and lbooColorValidoHombroDerecho):
            lObservaciones += "Asegúrese de que toda su vestimenta sea oscura y cubra sus hombros.\n"
            lbooColorValidoVestimenta = False

        if hombro_derecho_homogeneo or hombro_izquierdo_homogeneo:
            lObservaciones += "Verifique que su vestimenta no esté coloreada digitalmente.\n"
            lbooColorValidoVestimenta = False
        
        return {'valido': str(lbooColorValidoVestimenta)}, lObservaciones

    except Exception as e:
        error_details = traceback.format_exc()
        return {
            'error': "Error al VALIDAR el color de la vestimenta en la imagen",
            # 'valido': str(False)
            'valido': f"{str(e)}, {error_details}"
        }, str(e)

def FUN_COMPARAR_COLOR(pColor: list, pTipoComparacion: int, pValorComparacion: int, pVerificarTransparencia: bool) -> bool:
    """
    Compara los valores de un color (RGB o RGBA) con un valor dado, según el tipo de comparación.

    :param pColor: Lista de valores que representan un color.
    :param pTipoComparacion: Tipo de comparación (-1 para menor que, 0 para igual, 1 para mayor que).
    :param pValorComparacion: Valor de comparación.
    :param pVerificarTransparencia: Indica si se debe verificar el canal de transparencia.
    :return: Booleano indicando si se cumple la condición.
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

def FUN_OBTENER_COLORES_DOMINANTES(lista_colores, pintNumeroColores=10):
    """
    Identifica los colores dominantes a partir de una lista de colores.

    Parámetros:
    - lista_colores (list o str): Lista de colores en formato RGB, donde cada color es [R, G, B].
    - pintNumeroColores (int): Número de colores dominantes a identificar.

    Devuelve:
    list: Un array con los colores dominantes en formato RGB, ordenados del más dominante al menos dominante.
    """

    # Si lista_colores es un string, convertirlo a lista.
    if isinstance(lista_colores, str):
        lista_colores = ast.literal_eval(lista_colores)
    
    # Convertir la lista de colores a un array de NumPy
    lPixeles = numpy.array(lista_colores)
    
    # Verificar que el array tenga la forma (n, 3)
    if lPixeles.ndim != 2 or lPixeles.shape[1] != 3:
        raise ValueError("La lista de colores debe tener la forma (n, 3)")

    # Aplicar KMeans para encontrar los colores dominantes
    lKmeans = KMeans(n_clusters=pintNumeroColores, n_init=10, random_state=42)
    lKmeans.fit(lPixeles)

    # Obtener las etiquetas asignadas a cada píxel
    lEtiquetas = lKmeans.labels_
    # Contar la cantidad de píxeles en cada cluster
    lFrecuencias = numpy.bincount(lEtiquetas)
    # Ordenar los índices de los clusters de mayor a menor frecuencia
    indices_ordenados = numpy.argsort(-lFrecuencias)

    # Obtener los centros de los clusters y ordenarlos según su frecuencia
    lColores = lKmeans.cluster_centers_
    lColoresDominantes = lColores.astype(int)[indices_ordenados]

    return lColoresDominantes

def FUN_OBTENER_COLORES_HOMBRO(pImagen: numpy.ndarray, pPosicionHombro: tuple, pHombroIzquierdo: bool, pAnchoAreaHombro: int) -> list:
    """
    Obtiene los colores de una región del hombro de una persona en una imagen,
    garantizando que se obtengan todos los colores necesarios.

    :param pImagen: Imagen de la persona de la cual se obtendrán los colores del hombro.
    :param pPosicionHombro: Tupla que contiene la posición (fila, columna) del hombro en la imagen.
    :param pHombroIzquierdo: Booleano que indica si el hombro a analizar es el izquierdo (True) o el derecho (False).
    :param pAnchoAreaHombro: Ancho del área alrededor del hombro a analizar.
    :return: Lista de colores (en formato RGB) presentes en la región del hombro especificada.
    """
    lndaImagenRGB = cv2.cvtColor(pImagen, cv2.COLOR_BGR2RGB)
    lintAltoImagen, lintAnchoImagen = lndaImagenRGB.shape[:2]
    llisColoresHombro = []

    lintDivisionAnchoAreaHombro = pAnchoAreaHombro // 2

    # Cálculo de los límites de columna
    if pHombroIzquierdo:
        lintColumnaInicio = max(0, pPosicionHombro[0] - (pAnchoAreaHombro - 1))
        lintColumnaFin = min(lintAnchoImagen, pPosicionHombro[0] + 1)
    else:
        lintColumnaInicio = max(0, pPosicionHombro[0])
        lintColumnaFin = min(lintAnchoImagen, pPosicionHombro[0] + pAnchoAreaHombro)

    # Cálculo de los límites de fila:
    # Se inicia en el cálculo original, pero el límite superior se establece hasta el máximo índice vertical disponible.
    lintFilaInicio = max(0, pPosicionHombro[1] - lintDivisionAnchoAreaHombro)
    lintFilaFin = lintAltoImagen  # Se recorre hasta el último índice vertical disponible

    # # Dibujar el contorno del área del hombro en rojo sobre la imagen original.
    # # Se utiliza un grosor de 3 píxeles para aproximar los 2.5 píxeles solicitados.
    # cv2.rectangle(pImagen, (lintColumnaInicio, lintFilaInicio), (lintColumnaFin - 1, lintFilaFin - 1), (0, 0, 255), thickness=3)
    # # Dibujar un punto verde en la posición del hombro
    # cv2.circle(pImagen, (pPosicionHombro[0], pPosicionHombro[1]), radius=3, color=(0, 255, 0), thickness=-1)
    # cv2.imwrite("RESULTADO_AREA_HOMBRO.jpg", pImagen)

    # Recorriendo filas y columnas en el área especificada
    for lintPosicionFila in range(lintFilaInicio, lintFilaFin):
        for lintPosicionColumna in range(lintColumnaInicio, lintColumnaFin):
            llisColoresHombro.append(lndaImagenRGB[lintPosicionFila, lintPosicionColumna].tolist())

    return llisColoresHombro

def FUN_CALCULAR_HOMOGENEIDAD_COLOR(lista_colores: list) -> bool:
    """
    Verifica si todos los colores en la lista son iguales.

    :param lista_colores: Lista de colores (RGB) de la región del hombro.
    :return: True si todos los colores son iguales, False en caso contrario.
    """
    # Convertir la lista a un array de NumPy
    array_colores = numpy.array(lista_colores)
    # Calcular los colores únicos en el array (ya es de forma (n, 3))
    colores_unicos = numpy.unique(array_colores, axis=0)
    return len(colores_unicos) == 1

def FUN_VALIDAR_ESPACIO_BLANCO_HOMBRO(pImagen, ltupPosicionHombro, lbooEsIzquierdo):
    _, ancho, _ = pImagen.shape
    alto_hombro=ltupPosicionHombro[1]
    if lbooEsIzquierdo:
        # return FUN_COMPARAR_COLOR(pImagen[alto_hombro][0].tolist(), 1, 253, False)
        return FUN_OBTENER_HSL_RGB(pImagen[alto_hombro][0].tolist())[2] >= 0.90
    else:
        return FUN_OBTENER_HSL_RGB(pImagen[alto_hombro][ancho-1].tolist())[2] >= 0.90

def FUN_OBTENER_HSL_RGB(pColorRGB):
    # Unpack the RGB components
    r, g, b = pColorRGB
    
    # Normalize the values to the [0, 1] range
    r /= 255
    g /= 255
    b /= 255
    
    # Find the maximum and minimum values among r, g, b
    max_val = max(r, g, b)
    min_val = min(r, g, b)
    delta = max_val - min_val
    
    # Calculate Lightness
    l = (max_val + min_val) / 2

    # Calculate Saturation
    if delta == 0:
        s = 0
        h = 0  # Hue is undefined for achromatic colors, here we set it to 0
    else:
        s = delta / (1 - abs(2 * l - 1))
        
        # Calculate Hue
        if max_val == r:
            h = 60 * (((g - b) / delta) % 6)
        elif max_val == g:
            h = 60 * (((b - r) / delta) + 2)
        elif max_val == b:
            h = 60 * (((r - g) / delta) + 4)
    
    return h, s, l

# def FUN_VALIDAR_INTEGRIDAD(pImagen: cv2) -> bool:
#     """
#     Valida la integridad de una imagen intentando redimensionarla

#     :param pImagen: objeto de imagen OpenCV que se va a validar
#     :return: True si la imagen se redimensiona correctamente, False si ocurre una excepción
#     """
#     try:
#         cv2.resize(pImagen, (150, 150))
#         return True
#     except:
#         return False

# def exportar_a_excel(datos, directory):
#     xlsx_files = [f for f in os.listdir(directory)
#                   if os.path.isfile(os.path.join(directory, f)) and f.endswith('.xlsx')]
#     id = len(xlsx_files) + 1
#     df = pd.DataFrame(datos)
#     df.to_excel(os.path.join(directory, f'validacion_vestimenta{id}.xlsx'), index=False)

# # Rutas y procesamiento de imágenes
# ruta_carpeta_imagenes = "/home/antho/Descargas/validated_color"
# ruta_carpeta_excel = "/home/antho/Descargas/excel_validated_color"
# image_files = os.listdir(ruta_carpeta_imagenes)

# rutas_img = []
# Validez = []
# Observacion_obtenida = []
# contador = 0  # Contador para las imágenes procesadas

# for image_file in image_files:
#     ruta_imagen_rel = os.path.join('../validated_color/', image_file)
#     hyperlink = f'=HYPERLINK("{ruta_imagen_rel}", "{image_file}")'
#     ruta_imagen = os.path.join(ruta_carpeta_imagenes, image_file)
#     imagen = cv2.imread(ruta_imagen)
#     if imagen is None:
#         continue
#     if FUN_VALIDAR_INTEGRIDAD(imagen):
#         rutas_img.append(hyperlink)
#         Valido, Observacion = FUN_VALIDAR_COLOR_VESTIMENTA(imagen)
#         Validez.append(Valido)
#         Observacion_obtenida.append(Observacion)
#     contador += 1  # Incrementa el contador después de procesar una imagen
#     if contador % 3 == 0:
#         segundos = 145
#         print(f"Esperando {segundos} segundos después de procesar {contador} imágenes...")
#         time.sleep(segundos)

# # Preparar y exportar los datos a Excel
# arreglo = [
#     ['Ruta', rutas_img],
#     ['Validez Hombro', Validez],
#     ['Observacion', Observacion_obtenida]
# ]

# datos = {item[0]: item[1] for item in arreglo}
# exportar_a_excel(datos, ruta_carpeta_excel)

# # Cargar la imagen de prueba
# ruta_imagen = '/home/antho/Descargas/validated_color/1050452158.jpg'
# imagen = cv2.imread(ruta_imagen)

# # Asegurarse de que la imagen fue cargada correctamente
# if imagen is None:
#     print("Error: No se pudo cargar la imagen.")
# else:
#     # Validar la vestimenta
#     _, observaciones = FUN_VALIDAR_COLOR_VESTIMENTA(imagen)
#     print("Observaciones:", observaciones)