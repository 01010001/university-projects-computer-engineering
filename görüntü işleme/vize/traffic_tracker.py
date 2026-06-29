import cv2
import numpy as np


cap = cv2.VideoCapture('Test.mp4')

selected_areas = []
is_drawing = False
points = []
labels = []

# Lucas Kanada Parameters
lk_params = dict(winSize=(5, 5), maxLevel=3, criteria=(cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 10, 0.03))

def draw_polygon(event, x, y, flags, param):
    global points, selected_areas, area_type

    if event == cv2.EVENT_LBUTTONDOWN:
        points.append((x, y))
        if len(points) == 4:
            selected_areas.append((points, area_type))
            points = []
            redraw_areas()

def redraw_areas():
    global frame_copy
    frame_copy = frame_initial.copy()
    for area, label in selected_areas:
        pts = np.array(area, np.int32)
        pts = pts.reshape((-1, 1, 2))
        cv2.polylines(frame_copy, [pts], isClosed=True, color=area_colors[label], thickness=2)
    cv2.imshow("Select Areas", frame_copy)


ret, frame = cap.read()
if not ret:
    print("video okunamadı")
    cap.release()
    exit()

frame_initial = frame.copy()
frame_copy = frame_initial.copy()
cv2.imshow("Select Areas", frame_copy)

#  yaya yolu, kaldırım ve dörtyolun seçilmesi
area_colors = {"yayayolu": (0, 255, 0), "kaldirim": (255, 0, 0), "dortyol": (0, 0, 255)} 
for area_type in ["yayayolu", "kaldirim", "dortyol"]:
    print(f"dört nokta ile {area_type} alanını seçin, bitince 'q' basın.")
    cv2.setMouseCallback("Select Areas", draw_polygon)
    while True:
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

cv2.destroyAllWindows()


frame1_gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

prev_frame = frame1_gray


human_count = 0
vehicle_count = 0

yaya_alanlari = [a for a in selected_areas if a[1] == 'yayayolu']


vehicle_violation_count = {}

for i in range(len(yaya_alanlari)):
    yaya_adi = f"yayayolu{i+1}"
    vehicle_violation_count[yaya_adi] = 0


prev_points = None
frame_idx = 0

while True:
    
    ret, frame2 = cap.read()
    if not ret:
        break
    
    
    frame2_gray = cv2.cvtColor(frame2, cv2.COLOR_BGR2GRAY)
    
    
    diff = cv2.absdiff(frame1_gray, frame2_gray)
    kernel = np.ones((1, 1), np.uint8)

    opening_diff = cv2.morphologyEx(diff, cv2.MORPH_OPEN, kernel)

    _, thresh = cv2.threshold(opening_diff, 10, 255, cv2.THRESH_BINARY)

    #cv2.imshow("threshold", thresh)
    thresh = cv2.dilate(thresh, kernel, iterations=2)

    closed_mask = cv2.morphologyEx(thresh, cv2.MORPH_CLOSE, kernel, iterations=2)

    closed_mask_gaussian = cv2.GaussianBlur(closed_mask, (5, 5), 0)

    opening_diff2 = cv2.morphologyEx(closed_mask_gaussian, cv2.MORPH_OPEN, kernel)

    contours, _ = cv2.findContours(opening_diff2, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

    #cv2.imshow("opening diff", opening_diff2)

    current_points = []

    pedestrians_in_crossings = [] 

    for contour in contours:
        if cv2.contourArea(contour) < 1000:
            continue
        x, y, w, h = cv2.boundingRect(contour)
        aspect_ratio = h / float(w)
        center = (x + w // 2, y + h // 2)

        current_points.append(center)

        # contourdaki renk varyasyonu
        height, width = frame2.shape[0], frame2.shape[1]
        mask = np.zeros((height, width), dtype="uint8")
        cv2.drawContours(mask, [contour], -1, 255, -1)
        mean_val, stddev_val = cv2.meanStdDev(frame2, mask=mask)
        color_variation = stddev_val.mean()

        if aspect_ratio > 1.1 and color_variation > 40:
            label = "Human"
            color = (0, 255, 0)
            if any(cv2.pointPolygonTest(np.array(area), center, False) >= 0 for area, lbl in selected_areas if lbl == "yayayolu"):
                pedestrians_in_crossings.append(center)
        else:
            label = "Vehicle"
            color = (255, 0, 0)


        on_sidewalk = False 

        for area, lbl in selected_areas:
            if lbl == "kaldirim": 
                
                if cv2.pointPolygonTest(np.array(area), center, False) >= 0:
                    on_sidewalk = True  
                    break 
    
    
        on_pedestrian_crossing = []  

        for i, (area, lbl) in enumerate(selected_areas):
            if lbl == "yayayolu": 
                
                if cv2.pointPolygonTest(np.array(area), center, False) >= 0:
                    on_pedestrian_crossing.append(i) 


        if label == "Human" and not (on_sidewalk or on_pedestrian_crossing):
            color = (0, 255, 255)  
        elif label == "Vehicle" and on_pedestrian_crossing:
            
            if any(cv2.pointPolygonTest(np.array(area), ped_center, False) >= 0 for ped_center in pedestrians_in_crossings for area, lbl in selected_areas if lbl == "yayayolu"):
                color = (255, 0, 255) 
                for i in on_pedestrian_crossing:
                    cv2.putText(frame2, f"{i+1}. Yaya yolunda araç", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)
                    vehicle_violation_count[f"yayayolu{i+1}"] += 1

        cv2.rectangle(frame2, (x, y), (x + w, y + h), color, 2)
        cv2.putText(frame2, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)




        # Optical flow kısımları
        if prev_points is not None:
            current_points_np = np.array(current_points, dtype=np.float32).reshape(-1, 1, 2)
            prev_points_np = np.array(prev_points, dtype=np.float32).reshape(-1, 1, 2)
            next_points, status, error = cv2.calcOpticalFlowPyrLK(prev_frame, frame2_gray, prev_points_np, current_points_np, **lk_params)

            if next_points is not None:
                speed = np.linalg.norm(next_points - prev_points_np, axis=2)
                avg_speed_px_per_frame = np.mean(speed)
                
            
                fps = cap.get(cv2.CAP_PROP_FPS)
                avg_speed_px_per_second = avg_speed_px_per_frame * fps

                
                cv2.putText(frame2, f"{avg_speed_px_per_second:.2f} px/s", (x, y + h + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)



        
        for area, lbl in selected_areas:
            if lbl == "dortyol" and cv2.pointPolygonTest(np.array(area), center, False) >= 0:
                if label == "Human":
                    human_count += 1
                elif label == "Vehicle":
                    vehicle_count += 1



    
    for area, lbl in selected_areas:
        pts = np.array(area, np.int32)
        pts = pts.reshape((-1, 1, 2))
        cv2.polylines(frame2, [pts], isClosed=True, color=area_colors[lbl], thickness=2)



    # Görüntüyü göster.
    cv2.imshow('video akisi', frame2)
    frame1_gray = frame2_gray
    prev_frame = frame2_gray.copy()
    prev_points = current_points

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()

print(f"Dörtyolu kullanan yayaların sayısı: {human_count}")
print(f"Dörtyolu kullanan taşıtların sayısı: {vehicle_count}")
for key, value in vehicle_violation_count.items():
    print(f"{key} ihlal eden taşıt sayısı: {value}")
