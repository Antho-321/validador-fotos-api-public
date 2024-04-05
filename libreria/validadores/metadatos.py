from werkzeug.datastructures import FileStorage
import os
from PIL import Image

# Ancho y alto admitidos. Medido en pixeles
C_intAnchoMaixmo = 375
C_intAltoMaximo = 425

# Peso máximo de una fotografía en bytes (4MB)
C_intPesoMaximo  = 4000000

# Formatos y extensiones admitidos
garrFormatosImagenAdmitidos = ['JPEG', 'JPG'] 
garrExtensinoesImagenAdmitidas = ['.jpeg', '.jpg'] 

def FUN_VALIDAR_METADATOS(pImagen: dict, pArchivo: str):
    """
    Valida los metadatos de una imagen

    :parametros pMetadatos: un diccionario con los metadatos de la imagen
    :return: un diccionario con los metadatos y la validación
    """
    
    try:
        ldicMetadatos = FUN_OBTENER_METADATOS(pImagen, pArchivo)
        ldicObservaciones = {}
        FUN_VALIDAR_METADATOS_INDIVIDUAL(ldicObservaciones, ldicMetadatos)
        
        if len(ldicObservaciones) > 0: #Validamos si la imagen tiene errores u observaciones
            ldicMetadatos['valido'] = False
            ldicMetadatos['observaciones'] = ldicObservaciones

        return ldicMetadatos

    except:
        return {
            'error': "Error al VALIDAR los metadatos de la imagen"
        }

def FUN_OBTENER_METADATOS(pImagen: Image, pArchivo:FileStorage):
    """
    Obtiene los metadátos de una imagen

    :parametros archivo: FileStorage de Flask, obtenido de un formulario.
    :return: un diccionario con los metadatos
    """
    try:
        lNombreArchivo = pArchivo.filename
        lNombreImagen, lExtensionImagen = os.path.splitext(lNombreArchivo)

        lFormato = pImagen.format
        lTamanio = pImagen.size
        
        pArchivo.seek(0, 2)
        lPeso = pArchivo.tell() # / (1024 * 1024) para peso en MB

        metadatos = {
            "valido": True,
            "nombre": lNombreImagen,
            "extension": lExtensionImagen,
            "formato": lFormato,
            "ancho": lTamanio[0],
            "alto": lTamanio[1],
            "peso": lPeso,
        }
        return metadatos
    except:
        return {
            'error': "Error al OBTENER los metadatos de la imagen"
        }

def FUN_VALIDAR_METADATOS_INDIVIDUAL(pdicObservaciones:dict, pdicMetadatos:dict):
    lstrNombre = pdicMetadatos['nombre']
    lstrExtension = pdicMetadatos['extension']
    lstrFormato = pdicMetadatos['formato']
    lintAncho = pdicMetadatos['ancho']
    lintAlto = pdicMetadatos['alto']
    lintPeso = pdicMetadatos['peso']

    if len(lstrNombre) != 10 and not lstrNombre.isdigit():
        pdicObservaciones['errorNombre'] = "El nombre debe ser de 10 digitos"
        
    if lstrExtension not in garrExtensinoesImagenAdmitidas:
        pdicObservaciones['errorExtension'] = "La extension no es admitida"

    if lstrFormato not in garrFormatosImagenAdmitidos:
        pdicObservaciones['errorFormato'] = "El formato no es admitido"

    if lintAncho != C_intAnchoMaixmo:
        pdicObservaciones['errorAncho'] = "El ancho no es admitido"

    if lintAlto != C_intAltoMaximo:
        pdicObservaciones['errorAlto'] = "El alto no es admitido"

    if lintPeso > C_intPesoMaximo:
        pdicObservaciones['errorPeso'] = "El peso no es admitido"

    
