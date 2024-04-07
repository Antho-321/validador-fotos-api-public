from PIL import Image
import cv2
def FUN_GUARDAR_IMAGEN(pImagen: Image.Image, pNombreArchivo: str, pFormatoMinusculas: str) -> None:
    """
    Guarda una imagen en el formato especificado

    :parametro pImagen: objeto de imagen PIL que se va a guardar
    :parametro pNombreArchivo: nombre del archivo donde se guardará la imagen
    :parametro pFormatoMinusculas: formato en minúsculas en el que se guardará la imagen
    :return: None
    """
    # pImagen.save(f'{pNombreArchivo}.{pFormatoMinusculas}', f'{pFormatoMinusculas.upper()}')
    cv2.imwrite(f'{pNombreArchivo}.{pFormatoMinusculas}', pImagen)