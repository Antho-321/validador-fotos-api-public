import cv2
import face_recognition
from PIL import Image
import numpy as np
import base64
import io
from .consultor import datos_cedula

#Area de una fotografía válida
C_intAreaFoto = 375*425


def FUN_AUTENTICAR_ROSTRO(pImagen:cv2, pCedula:str):
    """
    Valida si una imagen contiene un rostro
    
    :parametros pImagen: np.ndarray de Numy, obtenido de una imagen.
    :parametros pCedula: Cedula de la persona a autenticar
    :return: un diccionario con el resultado de la autenticación
    """
    try:
        lRostroCodificado = FUN_CODIFICAR_ROSTROS(pImagen)
        if FUN_VALIDAR_NUMERO_DE_ROSTROS(lRostroCodificado):
            return {'error': "Error al DETECTAR el rostro en la imagen", "valido": str(False)}
        
        lFotoCedulaArray = FUN_ABRIR_FOTOGRAFIA_CEDULA(pCedula)
        if len(lFotoCedulaArray) == 0:
            return {"error": "Error al CARGAR la fotogrfia de la cedula", "valido": str(False)}


        lFotoCedulaCodificada = face_recognition.face_encodings(lFotoCedulaArray)[0]
        lAutenticacion = FUN_COMPARAR_ROSTROS(lRostroCodificado, lFotoCedulaCodificada)
        lPrecision = FUN_CALCULAR_PRECISION_COMPARACION(lRostroCodificado, lFotoCedulaCodificada)
        lPorcentaje = FUN_CALCULAR_PORCENTAJE_ROSTRO(pImagen)

        lPorcentajeValido = FUN_VALIDAR_PORCENTAJE_ROSTRO(lPorcentaje)
        lObservaciones = ""

        if not lAutenticacion[0]:
            lObservaciones = "La imagen seleccionada no coincide con la foto de la cedula\n"
            # return {"error": "La imagen seleccionada no coincide con la foto de la cedula", "valido": str(False)}
        
        if not lPorcentajeValido:
            lObservaciones = "El rostro esta muy cerca o muy lejano en la fotografia\n"
            # return {"error": "El rostro esta muy cerca o muy lejano en la fotografia", "porcentaje": str(lPorcentaje),"valido": str(False)}
        # print(lObservaciones)
        lValidacionFinal = lAutenticacion and lPorcentajeValido

        res = {
            "valido": str(lValidacionFinal),
            # "autenticacion": str(lAutenticacion[0]),
            # "coincidencia": lPrecision,
            # "info-rostro": {
            #     "porcentaje": lPorcentaje,
            #     "valido": str(lPorcentajeValido)
            # }
        }

        return res, lObservaciones
    except Exception as e:
        print("Error al AUTENTICAR el rostro en la imagen"+str(e))
        return {
            'error': "Error al AUTENTICAR el rostro en la imagen",
            "valido": str(False) + str(e),
            # 'a': str(e)
        }

def FUN_VALIDAR_ROSTRO(pImagen:cv2):
    """
    Valida una imagen sin autenticar

    :parametros pImagen: np.ndarray de Numpy, obtenido de una imagen.
    :return: True si la imagen contiene un rostro
    """
    try:
        lPorcentaje = FUN_CALCULAR_PORCENTAJE_ROSTRO(pImagen)
        lbooPorcentajeValido = FUN_VALIDAR_PORCENTAJE_ROSTRO(lPorcentaje)


        lObservaciones = "" 

        if not lbooPorcentajeValido:
            lObservaciones = "El rostro esta muy cerca o muy lejano en la fotografia\n"

        return {
            # 'porcentaje': lPorcentaje,
            'valido': str(lbooPorcentajeValido)
        }, lObservaciones
    except:
        return {
            'error': "Error al VALIDAR el rostro en la imagen",
            "valido": str(False)
        }

def FUN_CODIFICAR_ROSTROS(pImagen:np.ndarray):
    """
    Codifica los rostros de la imagen con face_recognition

    :parametros pImagen: np.ndarray de Numpy, obtenido de una imagen.
    :return: La codificación del rostro de la imagen en 128 bits.
    """

    lRostroCodificado = face_recognition.face_encodings(pImagen)
    return lRostroCodificado[0]

def FUN_VALIDAR_NUMERO_DE_ROSTROS(pRostroCodificado):
    """
    Valida si la imagen contiene un solo rostro

    :parametros pRostroCodificado: rostro codificado con face_recognition.
    :return: True si la imagen contiene un solo rostro
    """

    lNumeroDeRostros = len(pRostroCodificado)
    return lNumeroDeRostros == 1

def FUN_COMPARAR_ROSTROS(pRostroCodificado,pRostroCodificadoBase):
    """
    Compara los rostros de dos imagenes

    :parametros pRostroCodificado, pRostroCodificadoBase:rostros codificados con face_recognition.
    :return: True si los rostros coinciden
    """
    return face_recognition.compare_faces([pRostroCodificado],pRostroCodificadoBase)

def FUN_CALCULAR_PRECISION_COMPARACION(pRostroCodificado,pRostroCodificadoBase):
    """
    Calcula la precision de la comparación de dos rostros

    :parametros pRostroCodificado, pRostroCodificadoBase: rostros codificados con face_recognition.
    :return: True si los rostros coinciden
    """
    lDistancia = face_recognition.face_distance([pRostroCodificado],pRostroCodificadoBase)
    lDistancia = round(lDistancia[0] * 100)
    lPorcentajePrecision = 100 - round(lDistancia)

    return lPorcentajePrecision

def FUN_ABRIR_FOTOGRAFIA_CEDULA(pCedula:str):
    """
    Abre la fotografia de la cedula

    :parametros pCedula: el nombre de la cedula
    :return: la fotografia de la cedula en formato np.ndarray
    """
    try:
        lBase64Foto = datos_cedula.FUN_OBTENER_FOTO_CEDULA(pCedula)
        lFotoDecodificada = base64.b64decode(lBase64Foto)

        lImagenEnMemoria = io.BytesIO(lFotoDecodificada)
        lImagenPIL = Image.open(lImagenEnMemoria)

        return np.array(lImagenPIL) #lFotoGrayscale
    except:
        return []
    
def FUN_CALCULAR_PORCENTAJE_ROSTRO(pImagen:np.ndarray):
    """
    Calcula el porcentaje de rostro de una imagen

    :parametros pImagen: np.ndarray de Numpy, obtenido de una imagen.
    :return: El porcentaje de rostro de la imagen
    """
    lLocacionesDeRostros = face_recognition.face_locations(pImagen)
    top, right, bottom, left = lLocacionesDeRostros[0]

    lAreaRostro = (right - left) * (bottom - top)

    lPorcentajeRostro = (lAreaRostro / C_intAreaFoto) * 100
    return lPorcentajeRostro

def FUN_VALIDAR_PORCENTAJE_ROSTRO(pPorcentaje:int):
    """
    Valida el porcentaje de rostro de una imagen

    :parametros pImagen: np.ndarray de Numpy, obtenido de una imagen.
    :return: True si el porcentaje de rostro es mayor a 50
    """

    return pPorcentaje < 25

# def FUN_VALIDAR_PORCENTAJE_ROSTRO(pImagen:np.ndarray):
#     """
#     Valida el porcentaje de rostro de una imagen

#     :parametros pImagen: np.ndarray de Numpy, obtenido de una imagen.
#     :return: True si el porcentaje de rostro es mayor a 50
#     """
#     pPorcentaje = FUN_CALCULAR_PORCENTAJE_ROSTRO(pImagen)
#     return pPorcentaje > 50

# ruta_imagen='validated_color/0106174238.jpg'
# print(FUN_AUTENTICAR_ROSTRO(cv2.imread(ruta_imagen),'0106174238'))