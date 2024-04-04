from flask import Flask, jsonify, request, render_template, redirect
# from flask_wtf import FlaskForm


app = Flask(__name__)

@app.route('/validar-imagen', methods=['POST'])
def validarImagen():
    archivo = request.files['imagen']

    archivo.save(f'images/{archivo.filename}')

    return redirect("/home")
    return jsonify({
        "res": True
    })

@app.route('/home',methods=['GET'])
def getHome():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True, port=4000)