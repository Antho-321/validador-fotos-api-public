# from azure.cognitiveservices.vision.computervision import ComputerVisionClient
# from azure.cognitiveservices.vision.computervision.models import VisualFeatureTypes
# from msrest.authentication import CognitiveServicesCredentials

# subscription_key = "7d854ebf821149088c4a8b56b02b4d01"
# endpoint = "https://image-validator.cognitiveservices.azure.com/"

# cliente_computervision = ComputerVisionClient(endpoint, CognitiveServicesCredentials(subscription_key))

# def porcentaje_rostro_valido(ruta_imagen):
#     """
#     Determina si el porcentaje del rostro en una imagen está dentro de un rango aceptable.

#     Parámetros:
#     ruta_imagen (str): La ruta de la imagen a evaluar.

#     Devuelve:
#     bool: True si el porcentaje del rostro está entre 10% y 20%, False en caso contrario.
#     """
#     porcentaje = porcentaje_rostro(ruta_imagen)

#     return porcentaje >= 10 and porcentaje <= 20

# def porcentaje_rostro(ruta_imagen):
#     """
#     Calcula el porcentaje del área de la imagen que ocupa el rostro detectado.

#     Parámetros:
#     ruta_imagen (str): La ruta de la imagen a analizar.

#     Devuelve:
#     float: El porcentaje del área total de la imagen que ocupa el rostro detectado.
#     """
#     with open(ruta_imagen, "rb") as flujo_imagen:
#         caras_detectadas = cliente_computervision.analyze_image_in_stream(flujo_imagen, visual_features=[VisualFeatureTypes.faces])
    
#     ancho = caras_detectadas.faces[0].face_rectangle.width
#     alto = caras_detectadas.faces[0].face_rectangle.height
    
#     pixeles_rostro = ancho * alto
#     porcentaje_rostro = pixeles_rostro * 100 / 159375

#     return porcentaje_rostro