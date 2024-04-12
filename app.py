from flask import Flask, jsonify, request, render_template, redirect

#Librería
from libreria.validador_imagen import FUN_VALIDAR_IMAGEN

app = Flask(__name__)

# app.config['SERVER_NAME'] = 'http://127.0.0.1:4000'

@app.route('/validar-imagen', methods=['POST'])
def validarImagen():

    archivo = request.files['imagen']
    cedula = request.form['cedula']
    etnia = request.form['etnia']
    nacionalidad = request.form['nacionalidad']
    res = FUN_VALIDAR_IMAGEN(archivo,pCedula=cedula,pNacionalidad=nacionalidad,pEtnia=etnia)

    
    return jsonify(res)

@app.route('/sumar',methods=['POST'])
def sumar():
    lNumero1 = request.args.get('num1', type=int)
    lNumero2 = request.args.get('num2', type=int)

    res = lNumero1 + lNumero2
    
    return jsonify({'resultado': res})

@app.route('/suma',methods=['GET'])
def sumar():
    lNumero1 = request.args.get('num1', type=int)
    lNumero2 = request.args.get('num2', type=int)

    res = lNumero1 + lNumero2
    
    return jsonify({'resultado': res})

@app.route('/home',methods=['GET'])
def getHome():
    return render_template('index.html')


def goHome():
    return redirect('/home')
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=4000)
