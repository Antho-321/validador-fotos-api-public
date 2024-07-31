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

        #Creación de mensaje en caso de no ser válido
        lObservaciones = FUN_VALIDAR_METADATOS_INDIVIDUAL(ldicMetadatos)
        
        if len(lObservaciones) > 0: #Validamos si la imagen tiene errores u observaciones
            ldicMetadatos['valido'] = str(False)
            
        return ldicMetadatos, lObservaciones

    except:
        return {
            "error": "Error al VALIDAR los metadatos de la imagen",
            "valido": str(False)
        }, "Error en validación de metadatos"

def FUN_OBTENER_METADATOS(pImagen: Image, pArchivo:FileStorage):
    """
    Obtiene los metadátos de una imagen

    :parametros archivo: FileStorage de Flask, obtenido de un formulario.
    :return: un diccionario con los metadatos
    """
    try:
        lstrNombreArchivo = pArchivo.filename
        lstrNombreImagen, lstrExtensionImagen = os.path.splitext(lstrNombreArchivo)

        lstrFormato = pImagen.format
        larrTamanio = pImagen.size
        
        pArchivo.seek(0, 2)
        lintPeso = pArchivo.tell() # / (1024 * 1024) para peso en MB

        metadatos = {
            "valido": str(True),
            "nombre": lstrNombreImagen,
            "extension": lstrExtensionImagen,
            "formato": lstrFormato,
            "ancho": larrTamanio[0],
            "alto": larrTamanio[1],
            "peso": lintPeso,
        }
        return metadatos
    except:
        return {
            'error': "Error al OBTENER los metadatos de la imagen",
            "valido": str(False)
        }

def FUN_VALIDAR_METADATOS_INDIVIDUAL(pdicMetadatos:dict):
    lstrNombre = pdicMetadatos['nombre']
    lstrExtension = pdicMetadatos['extension']
    lstrFormato = pdicMetadatos['formato']
    lintAncho = pdicMetadatos['ancho']
    lintAlto = pdicMetadatos['alto']
    lintPeso = pdicMetadatos['peso']

    # zif len(lstrNombre) != 10 and not lstrNombre.isdigit():
    #     pdicObservaciones['errorNombre'] = "El nombre debe ser de 10 digitos"
    
    lstrMenasajeMetadatos = ""
    if lstrExtension not in garrExtensinoesImagenAdmitidas:
        # pdicObservaciones['errorExtension'] = "La extension no es admitida"
        lstrMenasajeMetadatos += "La extension no es admitida\n"

    if lstrFormato not in garrFormatosImagenAdmitidos:
        # pdicObservaciones['errorFormato'] = "El formato no es admitido"
        lstrMenasajeMetadatos += "El formato no es admitido\n"

    if lintAncho != C_intAnchoMaixmo:
        # pdicObservaciones['errorAncho'] = "El ancho no es admitido"
        lstrMenasajeMetadatos += "El ancho no es admitido\n"

    if lintAlto != C_intAltoMaximo:
        # pdicObservaciones['errorAlto'] = "El alto no es admitido"
        lstrMenasajeMetadatos += "El alto no es admitido\n"

    if lintPeso > C_intPesoMaximo:
        # pdicObservaciones['errorPeso'] = "El peso no es admitido"
        lstrMenasajeMetadatos += "El peso no es admitido\n"

    return lstrMenasajeMetadatos
