from ultralytics import YOLO
import pytesseract
import cv2
from fastapi import FastAPI, File, UploadFile, HTTPException
import easyocr
import numpy as np
from PIL import Image 
import io
from pathlib import Path

app = FastAPI()

#reader = easyocr.Reader(['pl', 'en'], gpu=False)

pytesseract.pytesseract.tesseract_cmd = r'C:/Program Files/Tesseract-OCR/tesseract.exe'

image_path = 'monet.jpg'




model = YOLO('book_detection.pt')
model_2 = YOLO('title_author_detection.pt')

@app.post("/title_recognise")
async def Begin(image: UploadFile = File(...)):

  content = await image.read()
  if not content:
        raise HTTPException(status_code=400, detail="Pusty plik")

    
  #results = model(image_path)
  #img = cv2.imread(image_path)

  np_arr = np.frombuffer(content, np.uint8)
  img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
  if img is None:
    raise HTTPException(status_code=400, detail="Nie udało się zdekodować obrazka w OpenCV")

  pil_img = Image.open(io.BytesIO(content)).convert("RGB")
  save_path = Path("co_dostal_python.jpg").resolve()
  pil_img.save(save_path)
  results = model(pil_img)
  print("Zapisano pod:", save_path)

  

  #results = model(content)
  #img = cv2.imread(content)

  if (len(results[0].boxes) > 0):
    box = results[0].boxes[0].xyxy[0].tolist()
    x_min, y_min, x_max, y_max = map(int, box)
    cropped_book = img[y_min:y_max, x_min:x_max]
    cv2.imwrite("przycieta_ksiazka.jpg", cropped_book)

    #image = cv2.imread("logen_wyciete.jpg")

    #print("Na razie dziala")

    title = model_2(cropped_book, save=True, conf=0.6)

    #print(title)
    extracted_info = {"title": "", "author": ""}

    
    if (len(title[0].boxes) > 0):
        for box in title[0].boxes:
          cls_id = int(box.cls[0])
          class_name = title[0].names[cls_id]
          box_coords = box.xyxy[0].tolist()
          x_min, y_min, x_max, y_max = map(int, box_coords)
          cropped_text = cropped_book[y_min:y_max, x_min:x_max]
          cv2.imwrite("przyciety_text.jpg", cropped_text)

          print(class_name)
         # ocr_results = reader.readtext(cropped_text)

          #detected_texts = [text for (bbox, text, prob) in ocr_results]
          #full_text = " ".join(detected_texts)

          full_text = pytesseract.image_to_string(cropped_text)

          full_text = full_text.replace('\n', ' ').strip()

          full_text = " ".join(full_text.split())

          if class_name == "title":
           extracted_info["title"] = full_text
          if class_name == "author":
            extracted_info["author"] = full_text
      
       # print('Znaleziono text')
       # for klucz, wartosc in extracted_info.items():
         # print(f"{klucz}: {wartosc}")
        return {"title": extracted_info["title"],
                "author": extracted_info["author"]}
  else:
    print('Nie znaleziono ksiazki') 
    return {"text": "Nic nie znaleziono"}


if __name__ == "__main__":      #odpalam serwer
    import uvicorn
    uvicorn.run("Probny_pipeline:app", host="127.0.0.1", port=8000, reload=True)

