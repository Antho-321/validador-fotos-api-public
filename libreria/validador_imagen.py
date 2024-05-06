from werkzeug.datastructures import FileStorage
import cv2
import numpy as np
import io
from PIL import Image

from libreria.validadores.metadatos import FUN_VALIDAR_METADATOS
from libreria.validadores.fondo import FUN_VALIDAR_FONDO
from libreria.validadores.postura import FUN_VALIDAR_POSTURA_CUERPO
from libreria.validadores.postura_microsoft import FUN_VALIDAR_POSTURA_CUERPO_MICROSOFT
from libreria.validadores.color_vestimenta import FUN_VALIDAR_COLOR_VESTIMENTA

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

        lResultadoValidaciones = {
            'cedula': pCedula,
            'nacionalidad': pNacionalidad,
            'etnia': pEtnia,
            'valido' : str(False)
        }

        lObservaciones = ""

        #Validaciones de metadatos
        lValidacionMetadatos = FUN_VALIDAR_METADATOS(lImagenPIL, pArchivo)
        lResultadoValidaciones['metadatos'], lObservaciones = lValidacionMetadatos

        print(lValidacionMetadatos[0]['valido'])
        if lValidacionMetadatos[0]['valido'] == str(False):
            lResultadoValidaciones['observaciones'] = lObservaciones
            return lResultadoValidaciones
        
        #validaciones de fondo
        lValidacionFondo = FUN_VALIDAR_FONDO(lImagenCV)
        lResultadoValidaciones['fondo'], lObservaciones = lValidacionFondo
        if lValidacionFondo[0]['valido'] == str(False):
            lResultadoValidaciones['observaciones'] = lObservaciones
            return lResultadoValidaciones
        

        #Validaciones de rostro
        if pNacionalidad.lower() == "ecuatoriana":
            lValidacionRostro, lObservaciones = FUN_AUTENTICAR_ROSTRO(lImagenNPArray, pCedula)
        else:
            lValidacionRostro, lObservaciones = FUN_VALIDAR_ROSTRO(lImagenNPArray)
        
        lResultadoValidaciones['rostro'] = lValidacionRostro
        if lValidacionRostro['valido'] == str(False):
            lResultadoValidaciones['observaciones'] = lObservaciones
            return lResultadoValidaciones
        
        #Validaciones de postura y vestimenta
        lValidacionColorVestimenta= {"valido": str(True),}

        if pEtnia.lower() == "mestiza" or pEtnia.lower() == "blanca":
            lValidacionPostura, lObservaciones = FUN_VALIDAR_POSTURA_CUERPO(lImagenCV)
            lValidacionColorVestimenta, aux = FUN_VALIDAR_COLOR_VESTIMENTA(lImagenNPArray)
            lObservaciones = lObservaciones+"\n"+aux
        else:
            lValidacionPostura, lObservaciones = FUN_VALIDAR_POSTURA_CUERPO_MICROSOFT(lImagenNPArray)

        lResultadoValidaciones['color_vestimenta'] = lValidacionColorVestimenta
        lResultadoValidaciones['postura'] = lValidacionPostura


        if lValidacionPostura['valido'] == str(False) or lValidacionColorVestimenta['valido'] == str(False):
            lResultadoValidaciones['observaciones'] = lObservaciones
            return lResultadoValidaciones

        lResultadoValidaciones['valido'] = str(True)
        return lResultadoValidaciones
    except Exception as e:
        print(e,"asssssasas")
        return {
            "error": "Error al procesar la imagen",
        } 