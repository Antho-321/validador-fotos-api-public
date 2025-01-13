# Comandos

## Comandos de sistema (Ubuntu 22.04)
### Instalación de Anaconda
```
# Replace <INSTALLER_VERSION> with the version of the installer file you want to download
# For example, https://repo.anaconda.com/archive/Anaconda3-2023.09-0-Linux-x86_64.sh
# All installers can be found at repo.anaconda.com/archive/
curl -O https://repo.anaconda.com/archive/Anaconda3-2024.06-1-Linux-x86_64.sh
```
```
bash Anaconda3-2024.06-1-Linux-x86_64.sh
```

### Instalación de paquetes correcto funcionamiento de librerías
```
sudo apt update
```
```
sudo apt install build-essential cmake g++ python3-dev
```
```
sudo apt install gcc-10 g++-10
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
