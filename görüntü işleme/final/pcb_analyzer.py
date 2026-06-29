import os
import cv2
import xml.etree.ElementTree as ET
import numpy as np

# Veri yolları
BASE_PATH = "veriseti"
REFERANCE_PATH = os.path.join(BASE_PATH, "Reference")
ROTATE_PATH = os.path.join(BASE_PATH, "rotation")
ANNOTATED_PATH = os.path.join(BASE_PATH, "Annotations")

print("Referance Path:", REFERANCE_PATH)
print("Rotate Path:", ROTATE_PATH)
print("Annotated Path:", ANNOTATED_PATH)

# Alt klasörler (kusur tipleri)
DEFECT_TYPES = ["Missing_hole", "Mouse_bite", "Open_circuit"]

def load_images_and_annotations():
    """
    Verisetindeki görüntüleri ve XML dosyalarını yükler.
    Returns:
        dict: Görseller ve etiketler.
    """
    data = {}
    # Referans görüntüsünü yükle
    ref_image_path = os.path.join(REFERANCE_PATH, os.listdir(REFERANCE_PATH)[0])
    reference_image = cv2.imread(ref_image_path)

    data["reference"] = {
        "image": reference_image,
        "path": ref_image_path
    }

    # Kusurlu görüntüleri ve etiketlerini yükle
    data["defects"] = []
    for defect in DEFECT_TYPES:
        defect_images_path = os.path.join(ROTATE_PATH, defect)
        defect_annotations_path = os.path.join(ANNOTATED_PATH, defect)

        for image_name in os.listdir(defect_images_path):
            if image_name.endswith(".jpg"):
                image_path = os.path.join(defect_images_path, image_name)
                annotation_path = os.path.join(defect_annotations_path, image_name.replace(".jpg", ".xml"))

                # Görüntü ve etiket ekle
                data["defects"].append({
                    "image": cv2.imread(image_path),
                    "image_path": image_path,
                    "annotation": parse_xml(annotation_path)
                })
    return data

def parse_xml(xml_path):
    """
    Bir XML dosyasını işler ve bounding box bilgilerini döner.
    """
    tree = ET.parse(xml_path)
    root = tree.getroot()

    objects = []
    for obj in root.findall("object"):
        name = obj.find("name").text
        bndbox = obj.find("bndbox")
        bbox = {
            "name": name,
            "xmin": int(bndbox.find("xmin").text),
            "ymin": int(bndbox.find("ymin").text),
            "xmax": int(bndbox.find("xmax").text),
            "ymax": int(bndbox.find("ymax").text),
        }
        objects.append(bbox)

    return objects

def align_images(reference_image, defect_image):
    """
    Referans görüntüsü ve kusurlu görüntüyü hizalar.

    Args:
        reference_image (np.ndarray): Referans görüntüsü.
        defect_image (np.ndarray): Kusurlu görüntü.

    Returns:
        aligned_image (np.ndarray): Referans görüntüsüne hizalanmış kusurlu görüntü.
        matrix (np.ndarray): Dönüşüm matrisi.
    """
    # ORB ile anahtar noktaları ve tanımlayıcıları bul
    orb = cv2.ORB_create(5000)
    keypoints1, descriptors1 = orb.detectAndCompute(reference_image, None)
    keypoints2, descriptors2 = orb.detectAndCompute(defect_image, None)

    # BFMatcher ile eşleşme bul
    bf = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True)
    matches = bf.match(descriptors1, descriptors2)
    matches = sorted(matches, key=lambda x: x.distance)  # En iyi eşleşmeler

    # En iyi eşleşmeleri kullanarak noktaları eşle
    src_pts = np.float32([keypoints1[m.queryIdx].pt for m in matches]).reshape(-1, 1, 2)
    dst_pts = np.float32([keypoints2[m.trainIdx].pt for m in matches]).reshape(-1, 1, 2)

    # RANSAC ile affine/perspektif dönüşüm matrisi hesapla
    matrix, mask = cv2.findHomography(dst_pts, src_pts, cv2.RANSAC, 5.0)

    # Dönüşümü uygula
    height, width = reference_image.shape[:2]
    aligned_image = cv2.warpPerspective(defect_image, matrix, (width, height))

    return aligned_image, matrix

def detect_defects(reference_image, aligned_image, image_name, output_dir, threshold=35):
    """
    Referans ve hizalanmış görüntüler arasındaki farklardan kusurları tespit eder.

    Args:
        reference_image (np.ndarray): Referans görüntüsü.
        aligned_image (np.ndarray): Hizalanmış kusurlu görüntü.
        image_name (str): Görüntünün adı (ör. "missing_hole_image_1").
        output_dir (str): Çıktı dosyalarının kaydedileceği dizin.
        threshold (int): Eşikleme değeri.

    Returns:
        defect_regions (list): Tespit edilen kusurların bounding box listesi.
        diff_image (np.ndarray): Fark haritası.
    """
    # Çıktı dizinini oluştur
    os.makedirs(output_dir, exist_ok=True)

    # Fark haritası oluştur
    diff = cv2.absdiff(reference_image, aligned_image)
    gray_diff = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
    # Görseli kaydet
    cv2.imwrite(os.path.join(output_dir, f"{image_name}_graydiff.png"), gray_diff)
    
    # Eşikleme
    _, thresh = cv2.threshold(gray_diff, threshold, 255, cv2.THRESH_BINARY)
    # Görseli kaydet
    cv2.imwrite(os.path.join(output_dir, f"{image_name}_threshold.png"), thresh)

    # Morfolojik işlemler
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 5))
    cleaned = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel)
    # Görseli kaydet
    cv2.imwrite(os.path.join(output_dir, f"{image_name}_cleaned.png"), cleaned)

    # Contour tespiti
    contours, _ = cv2.findContours(cleaned, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    # Bounding box'lar oluştur
    defect_regions = []
    min_area = 1
    for contour in contours:
        area = cv2.contourArea(contour)  # Konturun alanını hesapla
        if area < min_area:
            continue  # Eğer alan eşik değerin altındaysa, bu konturu atla
        x, y, w, h = cv2.boundingRect(contour)
        defect_regions.append((x, y, x + w, y + h))

    return defect_regions, diff


def visualize_detections(image, detected_boxes, annotated_boxes):
    """
    Tespit edilen ve gerçek bounding box'ları görüntü üzerine çizer.

    Args:
        image (np.ndarray): Görüntü.
        detected_boxes (list): Tespit edilen bounding box'lar [(xmin, ymin, xmax, ymax), ...].
        annotated_boxes (list): Gerçek bounding box'lar [(xmin, ymin, xmax, ymax), ...].

    Returns:
        np.ndarray: Bounding box'larla çizilmiş görüntü.
    """
    output_image = image.copy()

    # Gerçek bounding box'lar (Yeşil)
    for bbox in annotated_boxes:
        cv2.rectangle(output_image, (bbox[0], bbox[1]), (bbox[2], bbox[3]), (0, 255, 0), 2)

    # Tespit edilen bounding box'lar (Kırmızı)
    for bbox in detected_boxes:
        cv2.rectangle(output_image, (bbox[0], bbox[1]), (bbox[2], bbox[3]), (0, 0, 255), 2)

    return output_image

data = load_images_and_annotations()

reference_image = data["reference"]["image"]
results = []

# Define the output directory for saving images
output_dir = "output_images"
os.makedirs(output_dir, exist_ok=True)  # Create the directory if it doesn't exist

def comparison_of_boxes(detected_boxes, annotated_boxes):
    """
    Detected ve annotated kutular arasındaki ilişkiyi karşılaştırır.
    Args:
        detected_boxes (list): Algılanan bounding box listesi [(x1, y1, x2, y2), ...].
        annotated_boxes (list): Etiketli bounding box listesi [(x1, y1, x2, y2), ...].

    Returns:
        result (tuple): (detected_in_annotated, detected_not_in_annotated, annotated_not_in_detected)
    """
    detected_in_annotated = 0
    detected_not_in_annotated = 0
    annotated_not_in_detected = 0

    # Annotated kutular için sadece bir detected box say (kısmi çakışma dahil)
    for annotated in annotated_boxes:
        is_inside_any = False
        for detected in detected_boxes:
            if is_bounding_box_overlapping(detected, annotated):  # Kısmi çakışma kontrolü
                is_inside_any = True
                break  # Bir kez say ve diğer detected kutulara bakma
        if is_inside_any:
            detected_in_annotated += 1
        else:
            annotated_not_in_detected += 1

    # Detected kutuların annotated kutuların içinde veya kısmen çakışıp çakışmadığını kontrol et
    for detected in detected_boxes:
        is_inside_any = False
        for annotated in annotated_boxes:
            if is_bounding_box_overlapping(detected, annotated):  # Kısmi çakışma kontrolü
                is_inside_any = True
                break
        if not is_inside_any:
            detected_not_in_annotated += 1

    return detected_in_annotated, detected_not_in_annotated, annotated_not_in_detected

def is_bounding_box_overlapping(box1, box2):
    """
    İki bounding box'un kısmen çakışıp çakışmadığını kontrol eder.
    Args:
        box1 (tuple): İlk kutu koordinatları (x1, y1, x2, y2).
        box2 (tuple): İkinci kutu koordinatları (x1, y1, x2, y2).

    Returns:
        bool: box1 ve box2 kısmen çakışıyor mu?
    """
    x1, y1, x2, y2 = box1
    x1_b, y1_b, x2_b, y2_b = box2

    # Çakışma varsa, dikdörtgenler kesişiyor demektir
    return not (x2 < x1_b or x1 > x2_b or y2 < y1_b or y1 > y2_b)

for index, defect in enumerate(data["defects"]):
    defect_image = defect["image"]
    annotated_boxes = [(obj["xmin"], obj["ymin"], obj["xmax"], obj["ymax"]) for obj in defect["annotation"]]

    # Görüntü çakıştırma
    aligned_image, _ = align_images(reference_image, defect_image)
    
    # Generate a tagged filename
    defect_type = defect["annotation"][0]["name"]  # Use the defect type from the annotation
    image_name = f"{defect_type}_image_{index + 1}.jpg"

    # Kusur tespiti
    detected_boxes, diff_image = detect_defects(reference_image, aligned_image, image_name, output_dir)

    # Karşılaştırma
    detected_in_annotated, detected_not_in_annotated, annotated_not_in_detected = comparison_of_boxes(detected_boxes, annotated_boxes)

    # Sonuçları yazdır
    print(f"{image_name}:")
    print(f"  Detected inside annotated: {detected_in_annotated}")
    print(f"  Detected not in annotated: {detected_not_in_annotated}")
    print(f"  Annotated not in detected: {annotated_not_in_detected}")

    # Görselleştirme
    output_image = visualize_detections(aligned_image, detected_boxes, annotated_boxes)

    output_path = os.path.join(output_dir, image_name)

    # Save the image
    cv2.imwrite(output_path, output_image)
    print(f"Saved: {output_path}")