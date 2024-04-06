import tkinter as tk
from tkinterdnd2 import TkinterDnD, DND_FILES
from PIL import Image, ImageTk
from tkinter import Label
from tkinter import font as tkFont
from consultor_de_datos_cedula import base64_a_imagen, obtener_imagen_base64
from validador_de_metadatos import obtener_metadatos_imagen
from validador_de_color import porcentaje_blanco
from validador_de_rostro import porcentaje_rostro
from validador_de_cuerpo import postura_valida_cuerpo
# from autenticador_de_rostro import autenticar_rostro

def reset():
    # Clear the metadata and validation labels
    label_metadatos.config(text='')
    label_otras_validaciones.config(text='')
    
    # Reset the image labels to the initial state
    label_img1.config(image='')
    label_img1.image = None
    
    try:
        label_img2.config(image='')
        label_img2.image = None
    except:
        print()
    finally:
        label.config(text='Drag and drop an image here')

def drop(event):
    global label_img1, label_img2, label_metadatos, label_otras_validaciones, customFont
    txt_metadatos=""
    txt_otras_validaciones=""
    image_path = event.data
    metadatos=obtener_metadatos_imagen(image_path)
    image_ingreso = Image.open(image_path)
    image_ingreso = image_ingreso.resize((250, 300), Image.BICUBIC)
    photo = ImageTk.PhotoImage(image_ingreso)
    label_img1 = Label(root, image=photo)
    label_img1.place(x=50, y=50)
    label_img1.image = photo
    customFont = tkFont.Font(family="Helvetica", size=20)

    try:
        cedula = metadatos['nombre_archivo']
        image_cedula = base64_a_imagen(obtener_imagen_base64(cedula))
        image_cedula = image_cedula.resize((250, 300), Image.BICUBIC)
        photo = ImageTk.PhotoImage(image_cedula)
        label_img2 = Label(root, image=photo)
        label_img2.place(x=495, y=50)
        label_img2.image = photo

        txt_metadatos+=cedula
        txt_metadatos+="\n"+"\n"+metadatos['extension'][1:len(metadatos['extension'])]
        txt_metadatos+="\n"+"\n"+str(metadatos['peso']/1000)+" KB"
        txt_metadatos+="\n"+"\n"+str(metadatos['ancho'])+"x"+str(metadatos['alto'])

        txt_otras_validaciones+="Porcentaje de blanco: "+str(round(porcentaje_blanco(image_path)))+"%"
        txt_otras_validaciones+="\n Porcentaje de rostro: "+str(round(porcentaje_rostro(image_path)))+"%"
        txt_otras_validaciones+="\n Postura correcta: "+str(postura_valida_cuerpo(image_path))
        
        # t,m = autenticar_rostro(image_ingreso,image_cedula)
        # txt_otras_validaciones+="\n Autenticación: "+str(t)
        # txt_otras_validaciones+="\n" + str(m)


        label_metadatos = tk.Label(root, text=txt_metadatos, borderwidth=2, relief="solid", font=customFont)
        label_width = 175
        label_height = 300
        window_width = 800
        x = (window_width - label_width) // 2
        label_metadatos.place(x=x, y=50, width=label_width, height=label_height)

        label_otras_validaciones = tk.Label(root, text=txt_otras_validaciones, borderwidth=2, relief="solid", font=customFont)
        label_width = 700
        label_height = 200
        window_width = 1000
        x = (window_width - label_width) // 2
        label_otras_validaciones.place(x=x, y=375, width=label_width, height=label_height)
    except:
        label_otras_validaciones = tk.Label(root, text="Error en la imagen (posiblemente en los metadatos)", borderwidth=2, relief="solid", font=customFont)
        label_width = 625
        label_height = 200
        window_width = 800
        x = (window_width - label_width) // 2
        label_otras_validaciones.place(x=x, y=375, width=label_width, height=label_height)
    
    

root = TkinterDnD.Tk()
root.title('Drag and Drop File Path Display')
root.geometry("1000x800")

label = tk.Label(root, text='Drag and drop an image here', borderwidth=2, relief="solid")
label_metadatos = tk.Label(root)  # Placeholder for the metadata text
label_otras_validaciones = tk.Label(root)  # Placeholder for the other validations text
label.place(x=50, y=50, width=250, height=300)
label.drop_target_register(DND_FILES)
label.dnd_bind('<<Drop>>', drop)
reset_button = tk.Button(root, text='Reset', command=reset)
reset_button.place(x=350, y=580)  # Adjust the position as needed
root.mainloop()