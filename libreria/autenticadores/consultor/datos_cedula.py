import requests
import os
from xml.etree import ElementTree as ET
from dotenv import load_dotenv

load_dotenv()

def FUN_OBTENER_FOTO_CEDULA(pstrCedula:str, pstrTipoInformacion="fotoCedulaBase64"):
    """
    Realiza una solicitud a un servidor para obtener la imagen de una cedula

    :parametros pstrCedula: Cedula de identidad
    :return: Imagen de la cedula
    """
    lstrUrl =    os.getenv('SOAPURL')

    encabezados = {
        'Content-Type': 'application/soap+xml; charset=utf-8'
    }

    cuerpo = f"""<?xml version="1.0" encoding="utf-8"?>
    <soap12:Envelope xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"
                    xmlns:xsd="http://www.w3.org/2001/XMLSchema"
                    xmlns:soap12="http://www.w3.org/2003/05/soap-envelope">
    <soap12:Body>
        <{pstrTipoInformacion} xmlns="http://tempuri.org/">
        <cedula>{pstrCedula}</cedula>
        </{pstrTipoInformacion}>
    </soap12:Body>
    </soap12:Envelope>"""

    respuesta = requests.post(lstrUrl, data=cuerpo, headers=encabezados)

    if respuesta.status_code == 200:
        arbol = ET.ElementTree(ET.fromstring(respuesta.content))
        raiz = arbol.getroot()
        espacio_de_nombres = {'ns': 'http://tempuri.org/'}
        resultado = raiz.find(
            f'.//ns:{pstrTipoInformacion}Result', namespaces=espacio_de_nombres).text
        return resultado
    else:
        return f"Error: La solicitud ha fallado con el código de estado {respuesta.status_code}."
    
