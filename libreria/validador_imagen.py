from werkzeug.datastructures import FileStorage
import cv2
import numpy as np
import io
from PIL import Image

from libreria.validadores.metadatos import FUN_VALIDAR_METADATOS
from libreria.validadores.fondo import FUN_VALIDAR_FONDO
from libreria.autenticadores.rostro import FUN_AUTENTICAR_ROSTRO


def FUN_VALIDAR_IMAGEN(pArchivo:FileStorage, pCedula:str, pNacionalidad:str, pEtnia:str):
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
        lImagenNPArray = np.array(lImagenPIL)


        #Validaciones
        lValidacionMetadatos = FUN_VALIDAR_METADATOS(lImagenPIL, pArchivo)
        lValidacionFondo = FUN_VALIDAR_FONDO(lImagenCV)
        
        lResultadoValidaciones = {
            'cedula': pCedula,
            'valido' : str(False),
            'metadatos' : lValidacionMetadatos,
            'fondo' : lValidacionFondo,
            'nacionalidad': pNacionalidad,
            'etnia': pEtnia,
        }

        if pNacionalidad.lower() == "ecuatoriana":
            lAutenticacionRostro = FUN_AUTENTICAR_ROSTRO(lImagenNPArray, pCedula)
            lResultadoValidaciones['autenticacion'] = lAutenticacionRostro
        if pEtnia.lower() == "mestiza":
            lResultadoValidaciones['vestimenta'] = "True"
        
        return lResultadoValidaciones
    except Exception as e:
        return {
            "error": "Error al procesar la imagen",
        } 
