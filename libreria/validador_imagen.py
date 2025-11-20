from werkzeug.datastructures import FileStorage
import cv2
import numpy as np
import io
from PIL import Image
import traceback

from libreria.validadores.metadatos import FUN_VALIDAR_METADATOS
from libreria.validadores.fondo import FUN_VALIDAR_FONDO
from libreria.validadores.postura_cuerpo import FUN_VALIDAR_POSTURA_CUERPO
from libreria.validadores.postura_microsoft import FUN_VALIDAR_POSTURA_CUERPO_MICROSOFT
from libreria.validadores.color_vestimenta import FUN_VALIDAR_COLOR_VESTIMENTA
from libreria.validadores.postura_rostro import FUN_VALIDAR_POSTURA_ROSTRO

from libreria.autenticadores.rostro import FUN_AUTENTICAR_ROSTRO, FUN_VALIDAR_ROSTRO


def FUN_VALIDAR_IMAGEN(pArchivo:FileStorage, pCedula:str, pNacionalidad:str, pEtnia:str):
    """
    Valida una fotografía envíada desde un form en flask
    
    :parametros pArchivo: FileStorage de Flask, obtenido de un formulario.
    :return: un diccionario con los metadatos y validaciones
    """
    try:
    # Transformaciones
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
        lbooResultadoFinal = True
        lstrValidaciones = ""

        #Validaciones de metadatos-----------------
        lValidacionMetadatos = FUN_VALIDAR_METADATOS(lImagenPIL, pArchivo)
        lResultadoValidaciones['metadatos'], lObservaciones = lValidacionMetadatos

        if lValidacionMetadatos[0]['valido'] == str(False):
            lstrValidaciones += "Errores de archivo digital\n"+lObservaciones
            lResultadoValidaciones['observaciones'] = lstrValidaciones
            print(lResultadoValidaciones['observaciones'])
            return lResultadoValidaciones
        
        #validaciones de fondo----------------------
        lValidacionFondo = FUN_VALIDAR_FONDO(lImagenCV)
        lResultadoValidaciones['fondo'], lObservaciones = lValidacionFondo

        if lValidacionFondo[0]['valido'] == str(False):
            lstrValidaciones += lObservaciones
        
        #valciones de rostro------------------------
        if pNacionalidad.lower() == "ecuatoriana":
            lValidacionRostro, lObservaciones = FUN_AUTENTICAR_ROSTRO(lImagenNPArray, pCedula)
        else:
            lValidacionRostro, lObservaciones = FUN_VALIDAR_ROSTRO(lImagenNPArray)
        
        lResultadoValidaciones['rostro'] = lValidacionRostro


        if lValidacionRostro['valido'] == str(False):
            lstrValidaciones += lObservaciones
        
        #validaciones de postura y color vestimenta ----------------------------
        lValidacionColorVestimenta= {"valido": str(True),}

        if pEtnia.lower() == "mestiza" or pEtnia.lower() == "blanca":
            lValidacionPosturaCuerpo, lObservaciones = FUN_VALIDAR_POSTURA_CUERPO(lImagenCV)
            lValidacionColorVestimenta, aux = FUN_VALIDAR_COLOR_VESTIMENTA(lImagenNPArray)
            lValidacionPosturaRostro, aux2 = FUN_VALIDAR_POSTURA_ROSTRO(lImagenNPArray)
            lObservaciones = lObservaciones+ str(aux) + str(aux2)
        else:
            lValidacionPosturaCuerpo, lObservaciones = FUN_VALIDAR_POSTURA_CUERPO_MICROSOFT(lImagenNPArray)

        lResultadoValidaciones['color_vestimenta'] = lValidacionColorVestimenta
        lResultadoValidaciones['postura_cuerpo'] = lValidacionPosturaCuerpo
        lResultadoValidaciones['postura_rostro'] = lValidacionPosturaRostro
        
        if lValidacionPosturaCuerpo['valido'] == str(False) or lValidacionPosturaRostro['valido'] == str(False) or lValidacionColorVestimenta['valido'] == str(False):
            lstrValidaciones += lObservaciones

        if len(lstrValidaciones) > 5: #Validamos si la imagen tiene errores u observaciones
            lbooResultadoFinal = False

        lResultadoValidaciones['observaciones'] = lstrValidaciones

        lResultadoValidaciones['observaciones'] = lResultadoValidaciones['observaciones'].replace("\n", "; ")
        lResultadoValidaciones['valido'] = str(lbooResultadoFinal)
        return lResultadoValidaciones

    except Exception as e:
        error_details = traceback.format_exc()
        return {
            "error": f"Error al procesar la imagen: {str(e)} detalle: {error_details}"
        } 