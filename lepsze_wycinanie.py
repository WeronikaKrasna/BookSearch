from ultralytics import YOLO


model = YOLO('title_author_detection.pt')

results = model('monet.jpg', save=True)