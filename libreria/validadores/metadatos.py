from werkzeug.datastructures import FileStorage
import os
from PIL import Image

# Ancho y alto admitidos. Medido en pixeles
C_intAnchoMaixmo = 375
C_intAltoMaximo = 425

# Peso máximo de una fotografía en bytes (4MB)
C_intPesoMaximo  = 4000000

# Formatos y extensiones admitidos
arrFormatosImagenAdmitidos = ['JPEG', 'JPG'] 
arrExtensinoesImagenAdmitidas = ['.jpeg', '.jpg'] 

def FUN_VALIDAR_METADATOS(pImagen: dict, pArchivo: str):
    """
    Valida los metadatos de una imagen

    :parametros pMetadatos: un diccionario con los metadatos de la imagen
    :return: un diccionario con los metadatos y la validación
    """
    
    try:
        lMetadatos = FUN_OBTENER_METADATOS(pImagen, pArchivo)
        lObservaciones = {}
        FUN_VALIDAR_METADATOS_INDIVIDUAL(lObservaciones, lMetadatos)
        
        if len(lObservaciones) > 0: #Validamos si la imagen tiene errores u observaciones
            lMetadatos['valido'] = False
            lMetadatos['observaciones'] = lObservaciones

        return lMetadatos

    except:
        return {
            'error': "Error al VALIDAR los metadatos de la imagen"
        }

def FUN_OBTENER_METADATOS(pImagen: Image, pArchivo:FileStorage):
    """
    Obtiene los metadátos de una imagen

    # :parametros archivo: FileStorage de Flask, obtenido de un formulario.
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

def FUN_VALIDAR_METADATOS_INDIVIDUAL(pObservaciones:dict, pMetadatos:dict):
    lNombre = pMetadatos['nombre']
    lExtension = pMetadatos['extension']
    lFormato = pMetadatos['formato']
    lAncho = pMetadatos['ancho']
    lAlto = pMetadatos['alto']
    lPeso = pMetadatos['peso']

    if len(lNombre) != 10 and not lNombre.isdigit():
        pObservaciones['errorNombre'] = "El nombre debe ser de 10 digitos"
        
    if lExtension not in arrExtensinoesImagenAdmitidas:
        pObservaciones['errorExtension'] = "La extension no es admitida"

    if lFormato not in arrFormatosImagenAdmitidos:
        pObservaciones['errorFormato'] = "El formato no es admitido"

    if lAncho != C_intAnchoMaixmo:
        pObservaciones['errorAncho'] = "El ancho no es admitido"

    if lAlto != C_intAltoMaximo:
        pObservaciones['errorAlto'] = "El alto no es admitido"

    if lPeso > C_intPesoMaximo:
        pObservaciones['errorPeso'] = "El peso no es admitido"

    
