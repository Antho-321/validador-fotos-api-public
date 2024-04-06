from werkzeug.datastructures import FileStorage
import cv2
import numpy as np
import io
from PIL import Image

from libreria.validadores.metadatos import FUN_VALIDAR_METADATOS
from libreria.validadores.integridad import FUN_VALIDAR_INTEGRIDAD


def FUN_VALIDAR_IMAGEN(pArchivo:FileStorage):
    """
    Valida una fotografía envíada desde un form en flask
    
    :parametros pArchivo: FileStorage de Flask, obtenido de un formulario.
    :return: un diccionario con los metadatos y validaciones
    """
    try:
        #Transformaciones
        lImagenNP = np.fromstring(pArchivo.read(), np.uint8) #Tranforma el archivo a formato npArray
        lImagenCV = cv2.imdecode(lImagenNP, cv2.IMREAD_COLOR) 
        lImagenPIL = Image.open(io.BytesIO(lImagenNP))


        #Validaciones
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
