from dotenv import load_dotenv
import os

import io
from PIL import Image, ImageEnhance
from rembg import remove

import requests
import cv2

load_dotenv()

# endpoint = os.getenv('ENDPOINT_ANTHO')
# key = os.getenv('KEY_ANTHO')
# modo_eliminacion_fondo = "&mode=backgroundRemoval"
# url_eliminar_fondo = endpoint + modo_eliminacion_fondo
# encabezados = {'Content-type': 'application/octet-stream',
#            'Ocp-Apim-Subscription-Key': key}

def validar_colores_pixel(color):
    return comparar(color,10,1,True)

def comparar(valores,valor_comparacion, tipo_comparacion, verificar_a):
    """
    Evalúa una lista de valores contra un valor de comparación.

    Parámetros:
    valores (list): Lista de valores a comparar.
    valor_comparacion (int/float): Valor contra el cual se comparan los valores.
    tipo_comparacion (int): -1, 0, 1 para <, ==, > respectivamente.
    verificar_a (bool): Flag para realizar una verificación adicional.

    Devuele:
    bool: Resultado de la evaluación de todas las comparaciones.
    """
    resultado = True
    for i in range(len(valores)):
        if not verificar_a:
            if i == 3:
                break
        match tipo_comparacion:
            case -1:
                resultado *= valores[i] < valor_comparacion
            case 0:
                resultado *= valores[i] == valor_comparacion
            case 1:
                resultado *= valores[i] > valor_comparacion
    return resultado

def obtener_posicion_hombro_izquierdo(imagen_sin_fondo):
    cols, rows = imagen_sin_fondo.size

    for i in range(cols):
        for j in range(rows-1,-1,-1):
            if (not validar_colores_pixel(imagen_sin_fondo.getpixel((i, j-1)))):
                return (i,j)

def obtener_posicion_hombro_derecho(imagen_sin_fondo):
    cols, rows = imagen_sin_fondo.size

    for i in range(cols-1,-1,-1):
        for j in range(rows-1,-1,-1):
            if (not validar_colores_pixel(imagen_sin_fondo.getpixel((i, j-1)))):
                return (i,j)

def obtener_posicion_cuerpo_izquierda(imagen_sin_fondo):
    """
    Encuentra la posición del primer píxel no transparente situado en el extremo inferior izquierdo de una imagen con transparencia.

    Parámetros:
    imagen_sin_fondo (Image): Una instancia de la clase Image de la biblioteca PIL que representa la imagen a analizar.

    Devuelve:
    tuple: Una tupla (x, y) que representa la posición del primer píxel no transparente situado en el extremo inferior izquierdo de la imagen, o None si todos los píxeles son transparentes.

    """
    ancho, alto = imagen_sin_fondo.size

    for i in range(ancho):
        for j in range(alto-1,-1,-1):
            if validar_colores_pixel(imagen_sin_fondo.getpixel((i, j))):
                return (i,j)
    
    return None

def obtener_posicion_cuerpo_derecha(imagen_sin_fondo):
    """
    Encuentra la posición del primer píxel no transparente situado en el extremo inferior derecho de la imagen a analizar.

    Devuelve:
    tuple: Una tupla (x, y) que representa la posición del primer píxel no transparente situado en el extremo inferior derecho de la imagen, o None si todos los píxeles son transparentes.
    """
    ancho, alto = imagen_sin_fondo.size

    for y in range(alto-1, -1, -1):
        for x in range(ancho-1, -1, -1):
            if validar_colores_pixel(imagen_sin_fondo.getpixel((x, y))):
                return x, y
            
    return None

def obtener_colores_hombro_izquierdo(imagen_sin_fondo):
    pixeles_piel=[]
    posicion_hombro=obtener_posicion_hombro_izquierdo(imagen_sin_fondo)

    dimensiones_cuadrado_pixeles=10

    for i in range(posicion_hombro[1],posicion_hombro[1]+dimensiones_cuadrado_pixeles):
        for j in range(posicion_hombro[0],posicion_hombro[0]+dimensiones_cuadrado_pixeles):
            # print(f"Posición: ({j};{i})")
            pixeles_piel.append(imagen_sin_fondo.getpixel((j, i)))
    return pixeles_piel

def obtener_color_promedio(colores_rgba):
    suma_r=0
    suma_g=0
    suma_b=0
    suma_a=0
    for i in range(len(colores_rgba)):
        r,g,b,a=colores_rgba[i]
        suma_r+=r
        suma_g+=g
        suma_b+=b
        suma_a+=a

    return round(suma_r/len(colores_rgba)),round(suma_g/len(colores_rgba)),round(suma_b/len(colores_rgba)),round(suma_a/len(colores_rgba))

def verificar_color_traje_hombro(imagen_sin_fondo):
    return comparar(color_hombro_izquierdo(imagen_sin_fondo),110,-1, False)

def color_hombro_izquierdo(imagen_sin_fondo):
    colores_hombro_izquierdo=obtener_colores_hombro_izquierdo(imagen_sin_fondo)
    color_promedio=obtener_color_promedio(colores_hombro_izquierdo)
    return color_promedio

def obtener_posicion_y_cuerpo_superior(imagen_sin_fondo):
    ancho, alto = imagen_sin_fondo.size
    for y in range(alto):
        for x in range(ancho):
            if validar_colores_pixel(imagen_sin_fondo.getpixel((x, y))):
                return y
            
    return None

def eliminar_fondo(ruta_imagen):
    """
    Elimina el fondo de una imagen y devuelve la imagen resultante sin fondo.

    Parámetros:
    ruta_imagen (str): La ruta del archivo de la imagen a la que se le va a eliminar el fondo.

    Devuelve:
    Image: Una instancia de la clase Image de la biblioteca PIL que representa la imagen sin fondo.
    """
    with open(ruta_imagen, 'rb') as archivo_imagen:
        imagen = archivo_imagen.read()
        resultado = remove(imagen)
        imagen_sin_fondo = Image.open(io.BytesIO(resultado)).convert("RGBA")
        return imagen_sin_fondo

# def eliminar_fondo_api(ruta_imagen):
#     """
#     Elimina el fondo de una imagen y devuelve la imagen resultante sin fondo.

#     Parámetros:
#     ruta_imagen (str): La ruta del archivo de la imagen a la que se le va a eliminar el fondo.

#     Devuelve:
#     Image: Una instancia de la clase Image de la biblioteca PIL que representa la imagen sin fondo.
#     """
#     with open(ruta_imagen, 'rb') as f:
#         datos_imagen = f.read()
    
#     respuesta = requests.post(url_eliminar_fondo,
#                               data = datos_imagen,
#                               headers = encabezados)
    
#     imagen_sin_fondo = Image.open(io.BytesIO(respuesta.content))
    
#     return imagen_sin_fondo

def postura_valida_cuerpo(ruta_imagen):
    """
    Evalúa si la posición del cuerpo de una persona en una imagen es válida según criterios predefinidos.

    Parámetros:
    ruta_imagen (str): La ruta de la imagen a evaluar.

    Devuelve:
    bool: True si la posición del cuerpo es válida, False en caso contrario.
    """
    imagen_sin_fondo = eliminar_fondo(ruta_imagen)

    posicion_izquierda = obtener_posicion_cuerpo_izquierda(imagen_sin_fondo)
    posicion_derecha = obtener_posicion_cuerpo_derecha(imagen_sin_fondo)
    posicion_y_superior = obtener_posicion_y_cuerpo_superior(imagen_sin_fondo)
    
    return posicion_izquierda == (0,424) and posicion_derecha == (374,424) and posicion_y_superior>=8 and posicion_y_superior<=50

def guardar_imagen(imagen_pil):
    imagen_pil.save('output_image.png', 'PNG')

#Métodos para obtener el fondo de la imagen (en color negro)
# foreground_matting = "&mode=foregroundMatting"
# get_mask_object_url = endpoint + foreground_matting

# def get_mask(image_path):
#     """
#     Get Mask
#     """
#     with open(image_path, 'rb') as f:
#         img_data = f.read()
#     r = requests.post(get_mask_object_url,
#                       data=img_data,
#                       headers=encabezados)

#     mask_image = Image.open(io.BytesIO(r.content))
#     return mask_image

# def get_stats(image):
#     """
#     Pixel stats on mask image
#     """
#     image = image.convert('L')
#     ancho, alto = image.size
#     total_pixels = ancho * alto
#     black_pixels = 0

#     for x in range(ancho):
#         for y in range(alto):
#             if image.getpixel((x,y)) == 0:
#                 black_pixels += 1

#     white_pixels = total_pixels - black_pixels
#     pct_whitepixels = (white_pixels / total_pixels)*100
#     pct_blackpixels = (black_pixels / total_pixels)*100
#     return (pct_blackpixels, pct_whitepixels)

ruta_imagen=r"C:\Users\Administrador\Documents\INGENIERIA_EN_SOFTWARE\PRACTICAS\Primera_Revision\validator\results\sin_procesar\1728405927.jpg"
# ruta_imagen=r"C:\Users\Administrador\Documents\INGENIERIA_EN_SOFTWARE\PRACTICAS\Primera_Revision\validator\results\sin_procesar\1003881248.jpg"
imagen_sin_fondo=eliminar_fondo(ruta_imagen)
# print(obtener_posicion_hombro_derecho(imagen_sin_fondo))
# print(imagen_sin_fondo.getpixel((374, 424)))
guardar_imagen(imagen_sin_fondo)

# LA LIBRERÍA NO LE RECORTA A LA IMAGEN COMO DEBERÍA, YA QUE TAMBIÉN ELIMINA LA VESTIMENTA BLANCA DE LA SEÑORA INDÍGENA