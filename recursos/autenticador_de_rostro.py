import cv2
import face_recognition
from PIL import Image
import numpy as np

def autenticar_rostro(imagen_1, imagen_2):
    """
    Verifica que la persona de la primera imagen sea la misma que en la segunda imagen.
    Se usa la segunda imagen como referencia para la primera.

    Parámetros:
    imagen_1, imagen_2: imágenes en formato Image de PIL

    Devuelve
    tuple: 
    - (True, precision) en caso de autenticar a la persona.
    - (False, "") en caso de no autenticar a la persona. 
    - ("Error", mensaje) en caso de existir un error con la imagen suministrada.
    """
    imagen_1 = np.array(imagen_1)
    imagen_2 = np.array(imagen_2)

    if not verificar_numero_de_rostros(imagen_1):
        return False,"La imagen presenta más de un rostro o ninguno."

    imagen_1_codificada = codificar_rostro(imagen_1)
    imagen_2_codificada = codificar_rostro(imagen_2)

    autenticacion = comparar_imagenes(imagen_1_codificada, imagen_2_codificada)

    if autenticacion[0] == False:
        return False,"El rostro no coincide con la fotografía de la cédula."

    porcentaje =  calcular_precision_de_comparacion(imagen_1_codificada, imagen_2_codificada)

    return True, porcentaje

def codificar_rostro(imagen):
    """
    Ecuentra el rostro en la imagen y lo codifica con la librería face_recognition
    
    Parámetros:
    Imagen (NDArray[Any]): imagen en formato numpy array

    Devuelve:
    La codificación del rostro de la imagen en 128 bits.
    """ 
    codificar_de_rostro = face_recognition.face_encodings(imagen,num_jitters=10)

    return codificar_de_rostro[0]

def verificar_numero_de_rostros(imagen):
    """
    Verifca la cantidad de rostros en una fotografía

    Parámetros:
    Imagen (NDArray[Any]): imagen en formato numpy array

    Devuelve:
    True si la cantidad de rostros es  igual a 1, False si no.
    """
    numero_de_rostros = len(face_recognition.face_locations(imagen))

    return numero_de_rostros == 1


def comparar_imagenes(rostro_codificado_1, rostro_codificado_2):
    """
    Compara los rostros de dos imagenes.

    Parametros:
    imagen_1, imagen_2: imagenes codificadas en 128 bits.

    Devuelve
    True si los rostros de las fotografías coinciden, False si no. 
    """
    return face_recognition.compare_faces([rostro_codificado_1],rostro_codificado_2)

def calcular_precision_de_comparacion(rostro_codificado_1, rostro_codificado_2):
    """
    Calcula la precision de similitud de los rostros de las imagenes comparadas.

    Parametros:
    imagen_1, imagen_2: imagenes codificadas en 128 bits.

    Devuelve:
    int: retorna el porcentaje de precesión de la coincidencia de los rostros.
    """
    distancia = face_recognition.face_distance([rostro_codificado_1],rostro_codificado_2)
    distancia = round(distancia[0] * 100)
    precision = 100 - round(distancia)

    return precision
