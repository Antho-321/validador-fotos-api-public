import requests
from xml.etree import ElementTree as ET
import base64
import io
from PIL import Image

def obtener_informacion(cedula, tipo_informacion):
    """
    Realiza una solicitud a un servicio web para obtener información específica basada en la cédula proporcionada.

    Parámetros:
    cedula (str): El número de cédula para el cual se solicita la información.
    tipo_informacion (str): El tipo de información que se desea obtener del servicio web.

    Devuelve:
    str: La información solicitada como una cadena de texto, o un mensaje de error si la solicitud falla.
    """
    url = "http://201.159.223.10/Dinardap/WSverificar.asmx?"

    encabezados = {
        'Content-Type': 'application/soap+xml; charset=utf-8'
    }

    cuerpo = f"""<?xml version="1.0" encoding="utf-8"?>
    <soap12:Envelope xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                    xmlns:xsd="http://www.w3.org/2001/XMLSchema"
                    xmlns:soap12="http://www.w3.org/2003/05/soap-envelope">
    <soap12:Body>
        <{tipo_informacion} xmlns="http://tempuri.org/">
        <cedula>{cedula}</cedula>
        </{tipo_informacion}>
    </soap12:Body>
    </soap12:Envelope>"""

    respuesta = requests.post(url, data=cuerpo, headers=encabezados)

    if respuesta.status_code == 200:
        arbol = ET.ElementTree(ET.fromstring(respuesta.content))
        raiz = arbol.getroot()
        espacio_de_nombres = {'ns': 'http://tempuri.org/'}
        resultado = raiz.find(
            f'.//ns:{tipo_informacion}Result', namespaces=espacio_de_nombres).text
        return resultado
    else:
        return f"Error: La solicitud ha fallado con el código de estado {respuesta.status_code}."

def obtener_imagen_base64(cedula):
    return obtener_informacion(cedula,"fotoCedulaBase64")

def base64_a_imagen(texto_base64):
    """
    Convierte una cadena de texto en formato base64 a una imagen.

    Parámetros:
    texto_base64 (str): La cadena de texto codificada en base64 que representa los datos de la imagen.

    Devuelve:
    Image: Una instancia de la clase Image de la biblioteca PIL que representa la imagen decodificada.
    """
    bytes_imagen = base64.b64decode(texto_base64)
    imagen_en_memoria = io.BytesIO(bytes_imagen)
    imagen = Image.open(imagen_en_memoria)

    return imagen

def guardar_imagen(contenido_imagen):
    contenido_imagen.save('output_image.'+contenido_imagen.format.lower(), contenido_imagen.format)

cedula = "1004195200"
# texto = obtener_informacion(cedula,"fotoCedulaBase64")

imagen = base64_a_imagen(obtener_imagen_base64(cedula))
# imagen=base64_a_imagen(texto)
guardar_imagen(imagen)
# print(imagen)
