from ultralytics import YOLO



model = YOLO("book_detection.pt")


results = model()

