import pytesseract
from PIL import Image

pytesseract.pytesseract.tesseract_cmd = r'C:/Program Files/Tesseract-OCR/tesseract.exe'

image = Image.open('logen_wyciete.jpg')

text = pytesseract.image_to_string(image, lang='eng')


print("--- TUTAJ POWINIEN BYĆ TEKST ---")
print(text)