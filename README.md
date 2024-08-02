# Validador de fotos institucionales UTN

La siguiente guía tiene como finalidad mostrar la instalación y configuración de un servidor para el funcionamiento de la aplicación.

Se debe tener en consideración la versión del software a utilizar, en este caso se trabajará con:
- Ubuntu **22.04**
- Python **3.10.12** o **3.10.14**


# **Guía de instalación**
## 1. Paquetes de sistema operativo 
### 1.1. Actualización de sistema
- Comando para actualización del sistema operativo

    ~~~
    sudo apt update && sudo apt upgrade
    ~~~

### 1.2. Instalación de librerías de sistema operativo
- Cmake para el uso de librerías de inteligencia artificial
    ~~~
    sudo apt install cmake
    sudo apt install build-essential
    sudo apt install gcc-10 g++-10
    sudo apt-get install python3-opencv
    ~~~

### 1.3. Instalación de Anaconda
Se aconseja utilizar Anaconda para poder evitar errores de dependencias.
- Descarga de anaconda (modificar la versión si es necesario).
    ~~~
    curl -O https://repo.anaconda.com/archive/Anaconda3-2024.06-1-Linux-x86_64.sh
    ~~~

- Instalación de anaconda (modificar la dirección en caso de estar en otra carpeta)
    ~~~
    bash ~/Anaconda3-2024.06-1-Linux-x86_64.sh
    ~~~
## 2. Archivos de aplicación
### 2.1. Clonación del repositorio
#### 2.1.1. Creación de clave ssh publica para clonación del repositorio
- Moverse a la carpeta de claves ssh
    ~~~
    cd ~/.ssh
    ~~~
- Crear la llave ssh publica, modificando el correo.
    ~~~
    ssh-keygen -t ed25519 -C "<your_email@example.com>"
    ~~~
    Cambiar el nombre del archivo y agregar una contraseña si es necesario

- Iniciar el agente ssh
    ~~~
    eval "$(ssh-agent -s)"
    ~~~

- Agregar la nueva clave ssh al agente de claves
    ~~~
    ssh-add ~/.ssh/id_ed25519
    ~~~
    Cambiar el nombre del archivo si al momento de crear la clave se uso un nombre personalizado.
-Pedir al administrador del repositorio agregarlo a los colaboradores del proyecto y 

#### 2.1.2. clonar el repositorio en el sistema.
~~~
git clone git@github.com:Gortuz/validador-fotos-api.git
~~~
    
## 3. Instalación de librerías y Python
### 3.1. Comandos de anaconda 

1. Crear un entorno virtual con Python 3.10 con Anaconda
    ~~~
    conda create -n <nombre_del_entorno> python=3.10
    ~~~

2. Activar el entorno virtual para la instalación correcta de dependencias
    ```
    conda activate <nombre_del_entorno>
    ```

### 3.2. Instalación de dependencias con pip

1. Dirigirnos a carpeta donde se clonó el proyecto
    ~~~
    cd <ruta al proyecto>
    ~~~

2. Activar entorno virtual de Anaconda
    ~~~
    conda activate <nombre_del_entorno>
    ~~~

3. Verificar los paquetes instalados en el entorno virtual
    ~~~
    pip freeze
    ~~~

4. Instalar los paquetes del archivo requirements.txt
    ~~~
    pip install -r ./requirements.txt
    ~~~

## Verificación de funcionamiento
En caso de que la instalación de los paquetes haya concluído con éxito, ejecutar la aplicación para verificar su funcionamiento.
~~~
python ./app.py
~~~

En caso de existir algún error de ejecución, realizar los siguientes pasos
1. Desactivar y activar el entorno virtual de anaconda
    ~~~
    conda deactivate
    conda activate <nombre_del_entorno>
    ~~~

2. Reinstalar las siguientes dependencias
    ~~~
    conda install -c conda-forge gcc
    conda install dlib face_recognition
    ~~~

3. Ejecutar la aplicación nuevamente

## Consejos
1. Tener en cuenta que para la correcta ejecución de la aplicación, es necesario tener los **certificados de seguridad** creados y nombrados como se los esta usando en el script "app.py".


