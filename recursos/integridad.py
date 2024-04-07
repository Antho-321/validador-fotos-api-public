from PIL import Image
def FUN_VALIDAR_INTEGRIDAD(pImagen: Image.Image) -> bool:
    """
    Valida la integridad de una imagen intentando redimensionarla

    :parametro pImagenPil: objeto de imagen PIL que se va a validar
    :return: True si la imagen se redimensiona correctamente, False si ocurre una excepción
    """
    try:
        pImagen.resize((150, 150))
        return True
    except:
        return False
    
print()