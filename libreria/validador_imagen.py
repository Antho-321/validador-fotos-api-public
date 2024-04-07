from werkzeug.datastructures import FileStorage
import cv2
import numpy as np
import io
from PIL import Image

from libreria.validadores.metadatos import FUN_VALIDAR_METADATOS
from libreria.validadores.fondo import FUN_VALIDAR_FONDO


def FUN_VALIDAR_IMAGEN(pArchivo:FileStorage):
    """
    Valida una fotografía envíada desde un form en flask
    
    :parametros pArchivo: FileStorage de Flask, obtenido de un formulario.
    :return: un diccionario con los metadatos y validaciones
    """
    try:
        #Transformaciones
        lImagenNP = np.fromstring(pArchivo.read(), np.uint8) #Tranforma el archivo a formato npArray
        lImagenNP2 = np.frombuffer(lImagenNP, np.uint8)
        lImagenCV = cv2.imdecode(lImagenNP2, cv2.IMREAD_COLOR) 

        lImagenPIL = Image.open(io.BytesIO(lImagenNP))

        #Validaciones
        lValidacionMetadatos = FUN_VALIDAR_METADATOS(lImagenPIL, pArchivo)
        lValidacionFondo = FUN_VALIDAR_FONDO(lImagenCV)

        lResultadoValidaciones = {
            'valido' : str(False),
            'metadatos' : lValidacionMetadatos,
            'fondo' : lValidacionFondo
        }
        print(lResultadoValidaciones)
        return lResultadoValidaciones
    except Exception as e:
        print(e)
        return {
            "error": "Error al procesar la imagen",
        } 
