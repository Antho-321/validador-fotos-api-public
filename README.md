# Validador de fotos institucionales UTN

La siguiente guía tiene como finalidad mostrar la instalación y configuración de un servidor para el funcionamiento de la aplicación.

Se debe tener en consideración la versión del software a utilizar, en este caso se trabajará con:
- Ubuntu **22.04**
- Python **3.10.12** o **3.10.14**

## **Guía de instalación**
### 1. Paquetes de sistema operativo
- - - 
#### 1.1. Actualización de sistema
- Comando para actualización del sistema operativo

    ~~~
    sudo apt update && sudo apt upgrade
    ~~~

#### 1.2. Instalación de librerías de sistema operativo
- Cmake para el uso de librerías de inteligencia artificial
    ~~~
    sudo apt install cmake
    sudo apt install build-essential
    sudo apt install gcc-10 g++-10
    sudo apt-get install python3-opencv
    ~~~

#### 1.3. Instalación de Anaconda
Se aconseja utilizar Anaconda para poder evitar errores de dependencias.
- Descarga de anaconda (modificar la versión si es necesario).
    ~~~
    curl -O https://repo.anaconda.com/archive/Anaconda3-2024.06-1-Linux-x86_64.sh
    ~~~

- Instalación de anaconda (modificar la dirección en caso de estar en otra carpeta)
    ~~~
    bash ~/Anaconda3-2024.06-1-Linux-x86_64.sh
    ~~~
### 2. Archivos de aplicación
- - -
#### 2.1. Clonación del repositorio
Creación de clave ssh publica para clonación del repositorio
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

- Pedir al administrador del repositorio agregarlo a los colaboradores del proyecto y clonar el repositorio en el sistema
    ```
    git clone git@github.com:Gortuz/validador-fotos-api.git
    ```

## Comandos de anaconda 

### Creación de entorno virtual
Para el correcto funcionamiento de la aplicación se debe utilizar python 3.10
```
conda create -n <nombre del entorno> python=3.10
```
```
conda activate <nombre del entorno>
```
```
conda install -c conda-forge gcc
```
```
conda install dlib face_recognition
```

