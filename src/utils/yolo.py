
from ultralytics import YOLO
import cv2

model = YOLO("yolov8n.pt")

def is_dog_or_cat_yolo(image_path: str, output_path: str):
    """
    使用 YOLO 判斷是否有貓/狗+鳥...，並產生標記圖與物件細節。
    回傳：(是否找到, 類別label, 詳細描述)
    """
    results = model.predict(source=image_path, save=False, conf=0.5)
    image = cv2.imread(image_path)
    names = results[0].names
    boxes = results[0].boxes
    found = False
    target_label = None
    yolo_detail = None

    OXFORD_CLASSES = [
    "Abyssinian", "Bengal", "Birman", "Bombay", "British_Shorthair",
    "Egyptian_Mau", "Maine_Coon", "Persian", "Ragdoll", "Russian_Blue",
    "Siamese", "Sphynx",
    "american_bulldog", "american_pit_bull_terrier", "basset_hound", "beagle",
    "boxer", "chihuahua", "english_cocker_spaniel", "english_setter",
    "german_shorthaired", "great_pyrenees", "havanese", "japanese_chin",
    "keeshond", "leonberger", "miniature_pinscher", "newfoundland",
    "pomeranian", "pug", "saint_bernard", "samoyed", "scottish_terrier",
    "shiba_inu", "staffordshire_bull_terrier", "wheaten_terrier",
    "yorkshire_terrier"
    ]

    # 米克斯: cat, dog
    labels_of_interest = ["cat", "dog", "bird"] + OXFORD_CLASSES

    for box in boxes:
        cls_id = int(box.cls[0])
        label = names[cls_id].lower()
        if label in labels_of_interest:
            target_label = label
            found = True

            x1, y1, x2, y2 = map(int, box.xyxy[0])
            width = x2 - x1
            height = y2 - y1
            aspect_ratio = round(width / height, 2)
            conf = float(box.conf[0]) if hasattr(box, "conf") else 0.0

            yolo_detail = f"物種: {label}, 置信度: {conf:.2f}, 位置座標: ({x1},{y1}) 到 ({x2},{y2}), 寬高比: {aspect_ratio}"

            # 畫圖
            cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), thickness=4)
            cv2.putText(image, label, (x1, y1 - 10),
                        cv2.FONT_HERSHEY_SIMPLEX,
                        fontScale=1.5,
                        color=(0, 255, 0),
                        thickness=3)
            break  # 只回傳第一個符合的

    cv2.imwrite(output_path, image)
    return found, target_label, yolo_detail

