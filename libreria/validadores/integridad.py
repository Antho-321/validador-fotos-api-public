import cv2
import numpy
def FUN_VALIDAR_INTEGRIDAD(pImagen: numpy.ndarray) -> bool:
    """
    Valida la integridad de una imagen intentando redimensionarla

    :param pImagen: objeto de imagen OpenCV que se va a validar
    :return: True si la imagen se redimensiona correctamente, False si ocurre una excepción
    """
    try:
        cv2.resize(pImagen, (150, 150))
        return True
    except:
        return False
