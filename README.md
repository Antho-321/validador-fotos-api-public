# <span style="color:red">Validador de fotos institucionales UTN</span>

La siguiente guía tiene como finalidad mostrar la instalación y configuración de un servidor para el funcionamiento de la aplicación.

Se debe tener en consideración la versión del software a utilizar, en este caso se trabajará con:
- Ubuntu **22.04**.
- Python **3.10.12** o **3.10.14**.

# <span style="color:red">Guía de instalación</span>
## <span style="color:darkorange">1. Paquetes de sistema operativo</span>
### <span style="color:darkorange">1.1. Actualización de sistema</span>
- Comando para actualización del sistema operativo.

    ~~~
    sudo apt update && sudo apt upgrade
    ~~~

### <span style="color:darkorange">1.2. Instalación de librerías de sistema operativo</span>
- Cmake para el uso de librerías de inteligencia artificial.
    ~~~
    sudo apt install cmake
    sudo apt install build-essential
    sudo apt install gcc-10 g++-10
    sudo apt-get install python3-opencv
    ~~~

### <span style="color:darkorange">1.3. Instalación de Anaconda</span>
Se aconseja utilizar Anaconda para poder evitar errores de dependencias.
- Descarga de Anaconda (modificar la versión si es necesario).
    ~~~
    curl -O https://repo.anaconda.com/archive/Anaconda3-2024.06-1-Linux-x86_64.sh
    ~~~

- Instalación de Anaconda (modificar la dirección en caso de estar en otra carpeta).
    ~~~
    bash ~/Anaconda3-2024.06-1-Linux-x86_64.sh
    ~~~

- Recargar terminal.
    ~~~
    source ~/.bashrc
    ~~~
    
- Agregando conda al .bashrc
    ~~~
    nano ~/.bashrc
    ~~~
    Agregar lo siguiente al final del documento abierto
    ~~~
    # >>> conda initialize >>>
    # !! Contents within this block are managed by 'conda init' !!
    __conda_setup="$('/home/adminutn/anaconda3/bin/conda' 'shell.bash' 'hook' 2> /dev/null)"
    if [ $? -eq 0 ]; then
        eval "$__conda_setup"
    else
        if [ -f "/home/adminutn/anaconda3/etc/profile.d/conda.sh" ]; then
            . "/home/adminutn/anaconda3/etc/profile.d/conda.sh"
        else
            export PATH="/home/adminutn/anaconda3/bin:$PATH"
        fi
    fi
    unset __conda_setup
    # <<< conda initialize <<<

    ~~~

- Inicialización de Anaconda
    ~~~
    conda init
    ~~~
## <span style="color:purple">2. Obtener archivos de aplicación</span>
### <span style="color:purple">2.1. Clonación del repositorio</span>
#### <span style="color:purple">2.1.1. Creación de clave ssh pública para clonación del repositorio</span>
- Moverse a la carpeta de claves ssh.
    ~~~
    cd ~/.ssh
    ~~~
- Crear la llave ssh pública, modificando el correo.
    ~~~
    ssh-keygen -t ed25519 -C "<your_email@example.com>"
    ~~~
    Cambiar el nombre del archivo y agregar una contraseña si es necesario.

- Iniciar el agente ssh.
    ~~~
    eval "$(ssh-agent -s)"
    ~~~

- Agregar la nueva clave ssh al agente de claves.
    ~~~
    ssh-add ~/.ssh/id_ed25519
    ~~~
    Cambiar el nombre del archivo si al momento de crear la clave se usó un nombre personalizado.
- Pedir al administrador del repositorio agregarlo a los colaboradores del proyecto y 

#### <span style="color:purple">2.1.2. Clonar el repositorio en el sistema.</span>
~~~
git clone git@github.com:Gortuz/validador-fotos-api.git
~~~

## <span style="color:blue">3. Instalación de librerías y Python</span>
### <span style="color:green">3.1. Comandos de anaconda</span>

1. Crear un entorno virtual con Python 3.10 con Anaconda.
    ~~~
    conda create -n <nombre_del_entorno> python=3.10
    ~~~

2. Activar el entorno virtual para la instalación correcta de dependencias.
    ~~~
    conda activate <nombre_del_entorno>
    ~~~

### <span style="color:blue">3.2. Instalación de dependencias con pip</span>

1. Dirigirnos a la carpeta donde se clonó el proyecto.
    ~~~
    cd <ruta al proyecto>
    ~~~

2. Activar el entorno virtual de Anaconda.
    ~~~
    conda activate <nombre_del_entorno>
    ~~~

3. Verificar los paquetes instalados en el entorno virtual.
    ~~~
    pip freeze
    ~~~

4. Instalar los paquetes del archivo requirements.txt.
    ~~~
    pip install -r ./requirements.txt
    ~~~

## <span style="color:blue">Verificación de funcionamiento</span>
En caso de que la instalación de los paquetes haya concluido con éxito, ejecutar la aplicación para verificar su funcionamiento.
~~~
python ./app.py
~~~

En caso de existir algún error de ejecución, realizar los siguientes pasos:
1. Desactivar y activar el entorno virtual de anaconda.
    ~~~
    conda deactivate
    conda activate <nombre_del_entorno>
    ~~~

2. Reinstalar las siguientes dependencias.
    ~~~
    conda install -c conda-forge gcc
    conda install dlib face_recognition
    ~~~

3. Ejecutar la aplicación nuevamente.

## <span style="color:red">Consejos</span>
1. Tener en cuenta que para la correcta ejecución de la aplicación, es necesario tener los **certificados de seguridad** creados y nombrados como se los está usando en el script "app.py".
