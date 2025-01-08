from flask import Flask, jsonify, request, render_template, redirect, Response
from flask_cors import CORS
import ssl
#Librería
from libreria.validador_imagen import FUN_VALIDAR_IMAGEN

import xml.etree.ElementTree as ET

app = Flask(__name__)
CORS(app, origins="*", methods=["GET", "POST"], allow_headers=["Content-Type"])
#CORS(app, origins="https://apis.utn.edu.ec", methods=["GET", "POST"], allow_headers=["Content-Type"])


# app.config['SERVER_NAME'] = 'http://127.0.0.1:4000'

@app.route('/validar-imagen', methods=['POST'])
def validarImagen():
  
    archivo = request.files['imagen']
    print('Contenido de la solicitud:', archivo)
    cedula = request.form['cedula']
    etnia = request.form['etnia']
    nacionalidad = request.form['nacionalidad']
    res = FUN_VALIDAR_IMAGEN(archivo,pCedula=cedula,pNacionalidad=nacionalidad,pEtnia=etnia)

    
    return jsonify(res)
    
@app.route('/validar-imagen-json', methods=['POST'])
def validarImagenJson():
  
    # Imprimir el contenido de la solicitud recibida
    print('Contenido de la solicitud:', request.data)
    print('Contenido de la solicitud:', request.files)
    
    # Obtener la imagen y otros datos de la solicitud
    archivo = request.files['imagen']
    cedula = request.form['cedula']
    etnia = request.form['etnia']
    nacionalidad = request.form['nacionalidad']
    
    # Imprimir los datos obtenidos
    #print('archivo: ',archivo)
    #print('cedula: ',cedula)
    #print('etnia: ',etnia)
    #print('nacionalidad: ',nacionalidad)    
    
    res = FUN_VALIDAR_IMAGEN(archivo,pCedula=cedula,pNacionalidad=nacionalidad,pEtnia=etnia)

    #print('respuesta: ',res)
    return jsonify(res)
    
@app.route('/validar-imagen-xml', methods=['POST'])
def validarImagenXML():
    archivo = request.files['imagen']
    cedula = request.form['cedula']
    etnia = request.form['etnia']
    nacionalidad = request.form['nacionalidad']
    res = FUN_VALIDAR_IMAGEN(archivo, pCedula=cedula, pNacionalidad=nacionalidad, pEtnia=etnia)

    # Construir el XML
    root = ET.Element('resultado')
    for key, value in res.items():
        elemento = ET.SubElement(root, key)
        elemento.text = str(value)

    xml_response = ET.tostring(root, encoding='utf-8', method='xml')

    return Response(xml_response, mimetype='text/xml')

@app.route('/sumar',methods=['POST'])
def sumar():
    print('Contenido de la solicitud:', request.data)
    data = request.json
    lNumero1 = int(data.get('num1', 0))
    lNumero2 = int(data.get('num2', 0))
    print('lNumero1:', lNumero1)
    print('lNumero2:', lNumero2)

    if lNumero1 is not None and lNumero2 is not None:
        res = lNumero1 + lNumero2
        print('resultado: ', res)
        return jsonify({'resultado': res})
    else:
        return 'Parámetros num1 y num2 faltantes o no válidos', 400

@app.route('/suma',methods=['GET'])
def suma():
    print('Contenido de la solicitud:', request.data)
    data = request.json
    lNumero1_str = int(data.get('num1', 0))
    lNumero2_str = int(data.get('num2', 0))

    print('lNumero1:', lNumero1_str)
    print('lNumero2:', lNumero2_str)
    # Convertir los parámetros a enteros, utilizando 0 como valor predeterminado si no están presentes
    try:
        lNumero1 = int(lNumero1_str) if lNumero1_str else 0
        lNumero2 = int(lNumero2_str) if lNumero2_str else 0
    except ValueError:
        return 'Los parámetros num1 y num2 deben ser números enteros válidos', 400

    res = lNumero1 + lNumero2
    return jsonify({'resultado': res})
    
@app.route('/sumaTexto',methods=['GET'])
def sumaTexto():
    lNumero1 = request.args.get('num1', type=int)
    lNumero2 = request.args.get('num2', type=int)

    res = lNumero1 + lNumero2
    
    return str(res)

@app.route('/sumaXML',methods=['GET'])
def sumaXML():
    lNumero1 = request.args.get('num1', type=int)
    lNumero2 = request.args.get('num2', type=int)

    res = lNumero1 + lNumero2
    
    root = ET.Element('resultado')
    resultado = ET.SubElement(root, 'valor')
    resultado.text = str(res)
    xml_response = ET.tostring(root, encoding='utf-8', method='xml')

    return Response(xml_response, mimetype='text/xml')

@app.route('/home',methods=['GET'])
def getHome():
    return render_template('index.html')


def goHome():
    return redirect('/home')
if __name__ == '__main__':
    context = ssl.create_default_context(ssl.Purpose.CLIENT_AUTH)
    context.load_cert_chain(certfile='utn_edu_ec.crt', keyfile='clave.key')
    app.run(ssl_context=context, host='0.0.0.0', port=5001, debug=True)
    # app.run(host='0.0.0.0', port=5002, debug=True)