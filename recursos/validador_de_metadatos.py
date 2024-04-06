from PIL import Image, UnidentifiedImageError #Libería para abrir imágenes
import os

# Ancho y alto admitidos. Medido en pixeles
ANCHO = 375
ALTO = 425

# Peso máximo de una fotografía en bytes (4MB)
PESO_MAXIMO = 4000000

# Formatos y extensiones admitidos
formatos_imagen_admitidos = ['JPEG', 'JPG']
extensiones_imagen_admitidas = [".jpeg", ".jpg"]



def validar_metadatos_imagen(ruta_imagen:str):
    """
    Valida si los datos de una imagen son validos.

    Parámetros:
    ruta_imagen (str): Ruta de la imagen

    Devuelve:
    bool: True si es una imagen válida, False si no.
    """
    metadatos_imagen = obtener_metadatos_imagen(ruta_imagen)

    if "error" not in metadatos_imagen:
        nombre = validar_nombre_imagen(metadatos_imagen['nombre_archivo'])

        alto, ancho = metadatos_imagen['alto'], metadatos_imagen['ancho']
        dimensiones = validar_dimensiones_imagen(alto, ancho)

        peso = validar_peso_imagen(metadatos_imagen['peso'])

        extension = validar_nombre_imagen(metadatos_imagen['extension'])

        return nombre and dimensiones and peso and extension
    else:
        return False



def obtener_metadatos_imagen(ruta_imagen:str) -> dict:
    """
    Obtiene los metadatos de una imgagen (ancho, alto, nombre, extension, tamaño)
    
    Parámetros:
    ruta_imagen (str): La ruta de la imagen.

    Devuelve:
    dict: Meta datos de una imagen {ancho, alto, nombre, extension, tamaño} o mensajes de error.
    """
    try:
        image = Image.open(ruta_imagen)
        format = image.format

        if format in formatos_imagen_admitidos:
            ancho, alto = image.size
            nombre_archivo, extension = os.path.splitext(os.path.basename(ruta_imagen))
            peso = os.path.getsize(ruta_imagen)
            return {"ancho": ancho, "alto": alto, "nombre_archivo": nombre_archivo, "extension": extension, "peso": peso}
        else:
            return {"error": f"Imagen en un formato diferente a JPG o JPEG: {image.format}"}
    except UnidentifiedImageError:
        return {"error": "No se pudo identificar el formato de la imagen"}
    except Exception as e:
        return {"error": f"Error al procesar la imagen: {str(e)}"}
    

def validar_nombre_imagen(nombre_imagen:str):
    """
    Valida el nombre de la imagen según la cédula de la persona.

    Parámetros
    nombre_imagen (str): nombre de la imagen

    Devuelve: True si es un nombre válido (según numero de cédula), False si no.
    """
    return nombre_imagen == 10 and nombre_imagen.isdigit()
    
def validar_dimensiones_imagen(ancho:int, alto:int):
    """
    Valida las dimensiones de una imagen con los siguientes Parámetros:
        - ancho: 375px
        - alto: 475px

    Parámetros:
    ancho (int): ancho de la imagen
    alto (int): alto de la imagen

    Devuelve: 
        bool: True si las dimensiones son válidas , False si no.
    """
    return alto == ALTO and ancho == ANCHO
    
def validar_peso_imagen(peso_imagen:int):
    """
    Valida las dimensiones de una imagen con los siguientes Parámetros:
        - ancho: 375px
        - alto: 475px

    Parámetros:
        ancho (int): ancho de la imagen
        alto (int): alto de la imagen
    
    Devuelve: True si el peso no pasa de 4MB, False si no.
    """
    return peso_imagen <= PESO_MAXIMO
    
def validar_extension_imagen(extension_imagen:str):
    """
    Valida la extensión de la imagen. Solo son válidas:
        - .jpg
        - .jpeg

    Parámetros:
        extension_imagen (str): extension de la imagen
    
    Devuelve: True si tiene una extensión válida , False si no.
    """
    return extension_imagen.lower in extensiones_imagen_admitidas
