import requests
import os
from xml.etree import ElementTree as ET
from dotenv import load_dotenv

load_dotenv()

def FUN_OBTENER_FOTO_CEDULA(pstrCedula: str, pstrTipoInformacion="fotoCedulaBase64"):
    """
    Realiza una solicitud a un servidor para obtener la imagen de una cédula.
    
    :param pstrCedula: Cédula de identidad.
    :param pstrTipoInformacion: Tipo de información solicitada (por defecto "fotoCedulaBase64").
    :return: Imagen de la cédula o mensaje de error.
    """
    lstrUrl = os.getenv('SOAPURL')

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

    print("HTTP Status Code:", respuesta.status_code)
    print("Response content:", respuesta.text)

    if respuesta.status_code == 200:
        try:
            arbol = ET.ElementTree(ET.fromstring(respuesta.content))
            raiz = arbol.getroot()
            # Check for SOAP fault
            fault = raiz.find('.//{http://www.w3.org/2003/05/soap-envelope}Fault')
            if fault is not None:
                fault_detail = fault.find('detail')
                detalle = fault_detail.text if fault_detail is not None else "No additional detail provided."
                return f"SOAP Fault detected: {detalle}"
            # Process normal result
            espacio_de_nombres = {'ns': 'http://tempuri.org/'}
            resultado = raiz.find(f'.//ns:{pstrTipoInformacion}Result', namespaces=espacio_de_nombres).text
            return resultado
        except ET.ParseError as e:
            return f"XML Parse Error: {e}"
    else:
        return f"Error: La solicitud ha fallado con el código de estado {respuesta.status_code}."

# print(FUN_OBTENER_FOTO_CEDULA("1050298650"))