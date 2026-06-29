import pandas as pd
import numpy as np
from sklearn.cluster import AgglomerativeClustering
import heapq

# Excel okuma kısmı
mesafeler_df = pd.read_excel("mesafe_listesi_duzeltilmis.xlsx", index_col=0) 
mesafeler_df = mesafeler_df.iloc[0:, 0:]
noktalar_df = pd.read_excel("ihtiyac_listesi.xlsx")  
mesafe_matrix = mesafeler_df.to_numpy()
# print(mesafe_matrix)


# Kümeleme kısmı
agg_clustering = AgglomerativeClustering(
    n_clusters=15, 
    metric='euclidean', 
    linkage='ward', 
    compute_full_tree=True
)
mesafe_matrix_deposuz = mesafeler_df.iloc[0:45, 0:45].to_numpy()
# print("mesafe matrix deposuz", mesafe_matrix_deposuz)
# print("mesafe matris 2", mesafe_matrix_deposuz[0][0])
labels = agg_clustering.fit_predict(mesafe_matrix_deposuz)
noktalar_df['Küme'] = labels


# print("Mevcut sütunlar:", noktalar_df.columns)

# Kümeleri yazdırma kısmı
kume_dict = {}
nokta_id_sutun_adi = "Nokta ID"
for kume_id in range(15):
    kume_dict[kume_id] = noktalar_df[noktalar_df['Küme'] == kume_id][nokta_id_sutun_adi].tolist()

for kume_id, noktalar in kume_dict.items():
    print(f"Küme {kume_id}: {noktalar}")
print()

# İhtiyaç noktaları kısmı
ihtiyac_dict = {} #bu dict 1'den baslar max 45
for _, row in noktalar_df.iterrows():
    nokta_id = row[nokta_id_sutun_adi]
    ihtiyac_dict[nokta_id] = {"A": row["A"], "B": row["B"]}

# for nokta_id, ihtiyaclar in ihtiyac_dict.items():
#     print(f"Nokta {nokta_id}: A = {ihtiyaclar['A']}, B = {ihtiyaclar['B']}")
# Nokta 1: A = 1, B = 7
# Nokta 2: A = 4, B = 3

# Her küme için bir drone tanımladık
droneDict = {}
for kume_id in range(15):
    
    toplam_A = sum(noktalar_df[noktalar_df['Küme'] == kume_id]['A'])
    toplam_B = sum(noktalar_df[noktalar_df['Küme'] == kume_id]['B'])
    
    if toplam_A + toplam_B > 30:
        A_orantili = toplam_A/(toplam_A + toplam_B) #A = 25, B = 5.  
        B_orantili = toplam_B/(toplam_A + toplam_B)
        toplam_A = round(30*B_orantili)
        toplam_B = round(30*A_orantili)

    droneDict[kume_id] = {
        'kumesi': kume_id,        
        'A': toplam_A,            
        'B': toplam_B,            
        'km': 0.0,                
        'alacagi_yol': None,      
        'bulundugu_nokta': None,  
        'eksik_nokta': None       
    }

# Drone bilgilerini yazdırma
# for drone_id, drone_info in droneDict.items():
#     print(f"Drone {drone_id}: {drone_info}")

# Dijskstra algoritması kısmı
def dijkstra_shortest_path(start_node, distance_matrix, node_list):

    n = len(distance_matrix)
    visited = [False] * n
    min_heap = [(0, start_node)]  # (mesafe, düğüm)
    shortest_distances = {node: float('inf') for node in node_list}
    shortest_distances[start_node] = 0
    path = []
    
    while min_heap:
        current_distance, current_node = heapq.heappop(min_heap)
        # print("current node", current_node)
        if visited[current_node-1]:
            continue
        
        visited[current_node-1] = True
        path.append(current_node)

        for neighbor in node_list:
            # print(neighbor)
            if not visited[neighbor-1]:
                # print (visited[neighbor-1])
                distance = distance_matrix[current_node-1][neighbor-1]
                # print('distance', distance)
                new_distance = current_distance + distance
                # print("new distance", new_distance)
                if new_distance < shortest_distances[neighbor]:
                    # print("shortest distances", shortest_distances[neighbor])
                    shortest_distances[neighbor] = new_distance
                    # print("shortest distances", shortest_distances[neighbor])
                    heapq.heappush(min_heap, (new_distance, neighbor))
    
    total_distance = sum(shortest_distances[node] for node in node_list)
    return path, total_distance


# Her drone için rotaları kaydettik
for drone_id, drone_info in droneDict.items():
    kume_id = drone_info['kumesi']
    node_list = kume_dict[drone_id]  
    depot_node = 0  # Depo 0 
    
    if node_list:
        path, _ = dijkstra_shortest_path(depot_node, mesafe_matrix_deposuz, node_list)
        droneDict[kume_id]['alacagi_yol'] = path
    else:
        droneDict[kume_id]['alacagi_yol'] = []

# Drone bilgilerini yazma kısmı
for drone_id, drone_info in droneDict.items():
    print(f"Drone {drone_id}: Rota = {drone_info['alacagi_yol']}, Küme = {drone_info['kumesi']}")

# Drone hareketlerinin işlendiği kısım 
for drone_id, drone_info in droneDict.items():
    rota = drone_info['alacagi_yol']
    if not rota:  
        continue

    print(f"\nDrone {drone_id} harekete başlıyor.")
    toplam_km = 0
    drone_kapasite_A = drone_info['A']
    drone_kapasite_B = drone_info['B']
    eksik_noktalar = []

    # İleri hareket
    for i in range(len(rota) - 1):
        current_node = rota[i]
        next_node = rota[i + 1]
        # next_node = next_node -1
        if current_node == 0:
            current_node = 46

        hareket_mesafesi = mesafe_matrix[current_node-1][next_node-1]
        # print("hareket mesafesi", hareket_mesafesi)
        toplam_km += hareket_mesafesi
        droneDict[drone_id]['km'] += hareket_mesafesi
        droneDict[drone_id]['bulundugu_nokta'] = next_node

        # İhtiyaçları karşılama
        if next_node in ihtiyac_dict:
            ihtiyac_A = ihtiyac_dict[next_node]["A"]
            ihtiyac_B = ihtiyac_dict[next_node]["B"]

            verilen_A = min(drone_kapasite_A, ihtiyac_A)
            verilen_B = min(drone_kapasite_B, ihtiyac_B)

            drone_kapasite_A -= verilen_A
            drone_kapasite_B -= verilen_B
            ihtiyac_dict[next_node]["A"] -= verilen_A
            ihtiyac_dict[next_node]["B"] -= verilen_B
    
            if ihtiyac_dict[next_node]["A"] > 0 or ihtiyac_dict[next_node]["B"] > 0:
                eksik_noktalar.append(next_node)
        
        if current_node == 46:
            current_node = 'depo'
        if current_node == 0:
            current_node = 'depo'
        if next_node == 46:
            next_node = 'depo'
        if next_node == 0:
            next_node = 'depo'
        print(f"Drone {drone_id}: {current_node} -> {next_node} ({hareket_mesafesi} km). Toplam KM: {toplam_km}")
    
    # Geri hareket
    for i in range(len(rota) - 1, 0, -1):
        current_node = rota[i]
        next_node = rota[i - 1]
        # next_node = next_node -1
        if current_node == 0:
            current_node = 46

        hareket_mesafesi = mesafe_matrix[current_node-1][next_node-1]
        # print("hareket mesafesi", hareket_mesafesi)
        toplam_km += hareket_mesafesi
        droneDict[drone_id]['km'] += hareket_mesafesi
        droneDict[drone_id]['bulundugu_nokta'] = next_node

        if current_node == 46:
            current_node = 'depo'
        if current_node == 0:
            current_node = 'depo'
        if next_node == 46:
            next_node = 'depo'
        if next_node == 0:
            next_node = 'depo'
        print(f"Drone {drone_id}: {current_node} -> {next_node} ({hareket_mesafesi} km). Toplam KM: {toplam_km}")

    # Eksik nokta varsa çalışan kısım
    if eksik_noktalar:
        print(f"\nDrone {drone_id}: eksik noktaları tamamlamak için yeniden yola çıkıyor.")
        droneDict[drone_id]['A'] = 15
        droneDict[drone_id]['B'] = 15
        drone_kapasite_A = 15
        drone_kapasite_B = 15
        depo_node = 0  # Depo konumu
        
        current_node = 46 #depo
        next_node = eksik_noktalar[0]
        
        # Hareket mesafesi
        hareket_mesafesi = mesafe_matrix[current_node-1][next_node-1]
        toplam_km += hareket_mesafesi
        droneDict[drone_id]['km'] += hareket_mesafesi
        droneDict[drone_id]['bulundugu_nokta'] = next_node

        # Eksik nokta ihtiyaçlarını karşılama
        if next_node in ihtiyac_dict:
            ihtiyac_A = ihtiyac_dict[next_node]["A"]
            ihtiyac_B = ihtiyac_dict[next_node]["B"]

            verilen_A = min(drone_kapasite_A, ihtiyac_A)
            verilen_B = min(drone_kapasite_B, ihtiyac_B)

            drone_kapasite_A -= verilen_A
            drone_kapasite_B -= verilen_B
            ihtiyac_dict[next_node]["A"] -= verilen_A
            ihtiyac_dict[next_node]["B"] -= verilen_B
        
        if current_node == 46:
            current_node = 'depo'
        if current_node == 0:
            current_node = 'depo'
        if next_node == 46:
            next_node = 'depo'
        if next_node == 0:
            next_node = 'depo'
        print(f"Drone {drone_id}: {current_node} -> {next_node} ({hareket_mesafesi} km). Toplam KM: {toplam_km}")

        current_node = eksik_noktalar[0]
        next_node = 46

        hareket_mesafesi = mesafe_matrix[current_node-1][next_node-1]
        toplam_km += hareket_mesafesi
        droneDict[drone_id]['km'] += hareket_mesafesi
        droneDict[drone_id]['bulundugu_nokta'] = next_node

        if next_node in ihtiyac_dict:
            ihtiyac_A = ihtiyac_dict[next_node]["A"]
            ihtiyac_B = ihtiyac_dict[next_node]["B"]

            verilen_A = min(drone_kapasite_A, ihtiyac_A)
            verilen_B = min(drone_kapasite_B, ihtiyac_B)

            drone_kapasite_A -= verilen_A
            drone_kapasite_B -= verilen_B
            ihtiyac_dict[next_node]["A"] -= verilen_A
            ihtiyac_dict[next_node]["B"] -= verilen_B
        
        if current_node == 46:
            current_node = 'depo'
        if current_node == 0:
            current_node = 'depo'
        if next_node == 46:
            next_node = 'depo'
        if next_node == 0:
            next_node = 'depo'
        print(f"Drone {drone_id}: {current_node} -> {next_node} ({hareket_mesafesi} km). Toplam KM: {toplam_km}")
