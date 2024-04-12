from werkzeug.datastructures import FileStorage
import cv2
import numpy as np
import io
from PIL import Image

from libreria.validadores.metadatos import FUN_VALIDAR_METADATOS
from libreria.validadores.fondo import FUN_VALIDAR_FONDO
from libreria.validadores.postura import FUN_VALIDAR_POSTURA_CUERPO


from libreria.autenticadores.rostro import FUN_AUTENTICAR_ROSTRO, FUN_VALIDAR_ROSTRO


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
            lValidacionRostro = FUN_AUTENTICAR_ROSTRO(lImagenNPArray, pCedula)
            lResultadoValidaciones['rostro'] = lValidacionRostro
        else:
            lValidacionRostro = FUN_VALIDAR_ROSTRO(lImagenNPArray)
            lResultadoValidaciones['rostro'] = lValidacionRostro

        if pEtnia.lower() == "mestizo":
            lValidacionPostura = FUN_VALIDAR_POSTURA_CUERPO(lImagenNPArray)
        else:
            lValidacionPostura = {'valido': str(True)}

        lResultadoValidaciones['postura'] = lValidacionPostura
        
        lResultadoValidaciones['valido'] = FUN_VALIDAR_RESULTADOS(lValidacionMetadatos, lValidacionFondo, lValidacionRostro, lValidacionPostura)

        return lResultadoValidaciones
    except Exception as e:
        return {
            "error": "Error al procesar la imagen",
            "a": str(e)
        } 

def FUN_VALIDAR_RESULTADOS(pdictMetadatos:dict, pdictFondo:dict, pdicRostro:dict, pdicPostura:dict=True):
    """
    Toma todas la validaciones individuales y determina si es valido o no

    :parametros pdictMetadatos: dict con las validaciones de metadatos
    :parametros pdictFondo: dict con las validaciones de fondo
    :parametros pdicRostro: dict con las validaciones de rostro
    :return: un diccionario con el resultado de la validación
    """
    # lValidaciones = [pdictMetadatos, pdictFondo, pdicRostro]



    return pdictMetadatos['valido'] and pdictFondo['valido'] and pdicRostro['valido'] and pdicPostura['valido']