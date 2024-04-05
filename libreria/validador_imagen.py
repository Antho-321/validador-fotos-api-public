from werkzeug.datastructures import FileStorage
import cv2
import numpy as np
import io
from PIL import Image

from libreria.validadores.metadatos import FUN_VALIDAR_METADATOS


def FUN_VALIDAR_IMAGEN(pArchivo:FileStorage):
    try:
        lImagenNP = np.fromstring(pArchivo.read(), np.uint8) #Tranforma el archivo a formato npArray
        lImagenCV = cv2.imdecode(lImagenNP, cv2.IMREAD_COLOR) 
        lImagenPIL = Image.open(io.BytesIO(lImagenNP))

        lValidacionMetadatos = FUN_VALIDAR_METADATOS(lImagenPIL, pArchivo)

        lResultadoValidaciones = {
            'valido' : False,
            'metadatos' : lValidacionMetadatos
        }

        return lResultadoValidaciones
    except:
        return {
            "error": "Error al procesar la imagen"
        }

def FUN_TRANSOFORMACION_DE_ARCHIVO(pArchivo:FileStorage):
    """
    Transforma el archivo obtenido desde un request, para poder usarlo con la librería.

    :parametros archivo: FileStorage de Flask, obtenido de un formulario web con flask.
    :return: void, modifica las variables pasadas como parámetro.
    """
    return np.fromstring(pArchivo.read(), np.uint8) #Transformación a array de numpy

    
#Transformación del archivo 
