# Librerías necesarias para la instalación
## Instalación de paquetes de sistema (Para Ubuntu Server 22.04)
## Para python 3.10
### Actualización de sistema
~~~
sudo apt update
sudo apt upgrade
~~~

Instalación de CMake (3.22.1)
~~~
sudo apt install cmake
~~~
Instalación de pip (22.0.2)
~~~
sudo apt install python3-pip
~~~
Instalación openCV
~~~
sudo apt install python3-opencv
~~~

### Instalación de librerías
Para actualizar pip
~~~
python3 -m pip install --upgrade pip
~~~
Para instalar dlib
~~~
pip install dlib
~~~
Para instalar Pillow
~~~
pip install Pillow
~~~
Para instalar opencv
~~~
pip install opencv-python
~~~
Para instalar Flask
~~~
pip isntall Flask
~~~
Para instalar dotenv
~~~
pip install python-dotenv
~~~
Azure API
~~~
pip install azure-cognitiveservices-vision-computervision
~~~


Para instalar las demas dependecias ejectuar el siguiente comando en la carpeta donde se encuentre el repositorio.
Instalar requerimientos generales
~~~
pip install -r requirements.txt
~~~

Agregar al path las librerías
~~~
export PATH="$HOME/.local/bin:$PATH"
~~~