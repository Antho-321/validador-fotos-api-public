# def traverse_matrix_from_bottom_left(matrix):
#     pixeles=[]
#     rows = len(matrix)
#     cols = len(matrix[0]) if matrix else 0
#     for i in range(cols-1,-1,-1):
#         for j in range(rows-1,-1,-1):
#            pixeles.append(matrix[j][i]) 
#     return pixeles

# def get_image_zone(matrix):
#     pixeles_piel=[]
#     rows = len(matrix)
#     cols = len(matrix[0]) if matrix else 0
#     for i in range(cols):
#         for j in range(rows-1,-1,-1):
#             if(matrix[j-1][i]==0):
#                 posicion_hombro=(j,i)
#                 break
    
#     dimensiones_cuadrado_pixeles=4
#     for i in range(posicion_hombro[1],cols):
#         for j in range(posicion_hombro[0],rows):
#             pixeles_piel.append(matrix[j][i])
#     return pixeles_piel

# # Example matrix
# matrix = [
#     [0, 2, 3, 13, 22],
#     [4, 5, 6, 12, 23],
#     [7, 8, 9, 11, 24],
#     [14, 15, 16, 17, 25],
#     [18, 19, 20, 21, 26],
#     [27, 28, 29, 30, 31]
# ]

# print(traverse_matrix_from_bottom_left(matrix))

import cv2

def find_faces(image_path):
    image = cv2.imread(image_path)
    gray_img = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    haar_classifier = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
    faces = haar_classifier.detectMultiScale(gray_img, scaleFactor=1.1, minNeighbors=5)

    for (x, y, width, height) in faces:
        cv2.rectangle(image, (x, y), (x+width, y+height), (0, 255, 0), 2)

    cv2.imshow('Faces found', image)
    cv2.waitKey(0)
    cv2.destroyAllWindows()

if __name__ == '__main__':
    print("TEST")
    find_faces(r'C:\Users\Administrador\Documents\INGENIERIA_EN_SOFTWARE\PRACTICAS\Primera_Revision\validator\results\face_amount\0104651666.jpg')