import cv2

def preprocess_image(path):
    img = cv2.imread(path)
    img = cv2.resize(img, (640, 640))
    cv2.imwrite(path, img)
    return path
