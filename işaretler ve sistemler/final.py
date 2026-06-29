import librosa
import numpy as np
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
import soundfile as sf
from scipy.signal import butter, lfilter, wiener
import os
import json

# Band-pass filtre (insan sesi aralığı: 80–1200 Hz)
def bandpass_filter(data, sr, lowcut=80, highcut=1200, order=5):
    nyq = 0.5 * sr
    low = lowcut / nyq
    high = highcut / nyq
    b, a = butter(order, [low, high], btype='band')
    return lfilter(b, a, data)

# RMS -> dB dönüşümü
def rms_to_db(frame):
    rms = np.sqrt(np.mean(frame**2) + 1e-10)
    return 20 * np.log10(rms)

# MSE hesaplama
def calculate_mse(original, processed):
    return np.mean((original - processed)**2)

# SNR hesaplama
def calculate_snr(original, processed):
    signal_power = np.mean(original**2)
    noise_power = np.mean((original - processed)**2)
    if noise_power == 0:
        return float('inf')
    return 10 * np.log10(signal_power / noise_power)

# Spektogram ve FFT analizi
def create_analysis_plot(original, noisy, cleaned, sr, filename):
    fig, axes = plt.subplots(3, 3, figsize=(15, 12))
    
    # Zaman ekseni
    time = np.arange(len(original)) / sr
    
    # Frekans ekseni (FFT için)
    freqs = np.fft.fftfreq(len(original), 1/sr)[:len(original)//2]
    
    signals = [original, noisy, cleaned]
    titles = ['Original', 'Noisy', 'Cleaned']
    
    for i, (signal, title) in enumerate(zip(signals, titles)):
        # Zaman dalga formu
        axes[i, 0].plot(time, signal)
        axes[i, 0].set_title(f'{title} - Zaman Dalga Formu')
        axes[i, 0].set_xlabel('Zaman (s)')
        axes[i, 0].set_ylabel('Genlik')
        
        # FFT
        fft = np.abs(np.fft.fft(signal))[:len(signal)//2]
        axes[i, 1].plot(freqs, fft)
        axes[i, 1].set_title(f'{title} - FFT')
        axes[i, 1].set_xlabel('Frekans (Hz)')
        axes[i, 1].set_ylabel('Genlik')
        axes[i, 1].set_xlim(0, 8000)
        
        # Spektogram
        D = librosa.amplitude_to_db(np.abs(librosa.stft(signal)), ref=np.max)
        img = librosa.display.specshow(D, sr=sr, x_axis='time', y_axis='hz', ax=axes[i, 2])
        axes[i, 2].set_title(f'{title} - Spektogram')
        plt.colorbar(img, ax=axes[i, 2], format='%+2.0f dB')
    
    plt.tight_layout()
    plt.savefig(filename, dpi=300, bbox_inches='tight')
    plt.close()

def process_audio_file(noisy_path, original_path):
    # 1. Ses dosyalarını yükle
    ses, sr = librosa.load(noisy_path, sr=None)
    original_ses, _ = librosa.load(original_path, sr=sr)
    
    # Uzunlukları eşitle
    min_len = min(len(ses), len(original_ses))
    ses = ses[:min_len]
    original_ses = original_ses[:min_len]
    
    # 2. Band-pass filtre uygula (insan sesi)
    ses_filtreli = bandpass_filter(ses, sr)
    
    # 3. Wiener filtresi ile sürekli arka plan gürültüsünü azalt
    ses_filt_wiener = wiener(ses_filtreli)
    
    # Frame ayarları
    frame_size = 512
    hop_length = 512
    
    # 4. Enerji hesapla
    enerjiler = []
    for i in range(0, len(ses_filt_wiener), hop_length):
        frame = ses_filt_wiener[i:i+frame_size]
        enerji = np.sum(frame**2)
        enerjiler.append(enerji)
    enerjiler = np.array(enerjiler)
    
    # 5. Yüksek enerjili frame'leri seç
    esik = np.mean(enerjiler) * 0.5
    sesli_frame_indeksleri = np.where(enerjiler > esik)[0]
    
    # 6. MFCC çıkar
    mfcc_listesi = []
    for i in sesli_frame_indeksleri:
        start = i * hop_length
        frame = ses_filt_wiener[start:start+frame_size]
        if len(frame) == frame_size:
            mfcc = librosa.feature.mfcc(y=frame, sr=sr, n_mfcc=13, n_fft=min(512, len(frame)))
            mfcc_mean = np.mean(mfcc, axis=1)
            mfcc_listesi.append(mfcc_mean)
    mfcc_listesi = np.array(mfcc_listesi)
    
    # 7. K-means ile kümeleme (2 küme: temiz - gürültü)
    kmeans = KMeans(n_clusters=2, random_state=0).fit(mfcc_listesi)
    etiketler = kmeans.labels_
    
    # 8. Frame kümeleri ayır
    gurultu_frame_indeksleri = sesli_frame_indeksleri[etiketler == 0]
    temiz_frame_indeksleri = sesli_frame_indeksleri[etiketler == 1]
    mfcc_temiz = mfcc_listesi[etiketler == 1]
    
    # 9. Temizlenmiş ses oluştur
    ses_temizlenmis = np.copy(ses_filt_wiener)
    agresiflik = 1.5  # Gürültü azaltma oranı
    
    # 10. Gürültülü frame'leri benzer temiz frame'e benzet
    for i, idx in enumerate(gurultu_frame_indeksleri):
        start = idx * hop_length
        end = start + frame_size
        if end > len(ses_filt_wiener):
            end = len(ses_filt_wiener)
    
        gurultu_frame = ses_filt_wiener[start:end]
        gurultu_db = rms_to_db(gurultu_frame)
        gurultu_mfcc = mfcc_listesi[etiketler == 0][i]
    
        mesafeler = np.linalg.norm(mfcc_temiz - gurultu_mfcc, axis=1)
        en_yakin_idx = np.argmin(mesafeler)
        temiz_frame_idx = temiz_frame_indeksleri[en_yakin_idx]
    
        t_start = temiz_frame_idx * hop_length
        t_end = t_start + frame_size
        if t_end > len(ses_filt_wiener):
            t_end = len(ses_filt_wiener)
    
        temiz_frame = ses_filt_wiener[t_start:t_end]
        temiz_db = rms_to_db(temiz_frame)
    
        fark_db = gurultu_db - temiz_db
        guc_azaltma_orani = 10 ** (-fark_db * agresiflik / 20)
        ses_temizlenmis[start:end] *= guc_azaltma_orani
    
    return ses, ses_temizlenmis, original_ses, sr


def main():
    # Klasör yolları
    noisy_folder = "noisy"
    original_folder = "original"
    results_folder = "results"
    
    # Sonuç klasörlerini oluştur
    os.makedirs(results_folder, exist_ok=True)
    os.makedirs(os.path.join(results_folder, "visualizations"), exist_ok=True)
    os.makedirs(os.path.join(results_folder, "cleaned_audio"), exist_ok=True)
    
    
    results = []
    
    for filename in os.listdir(noisy_folder):
        if filename.endswith('.wav'):
            noisy_path = os.path.join(noisy_folder, filename)
            original_path = os.path.join(original_folder, filename)
            
            if os.path.exists(original_path):
                print(f"İşleniyor: {filename}")
                
                
                noisy_audio, cleaned_audio, original_audio, sr = process_audio_file(noisy_path, original_path)
                
                
                mse_before = calculate_mse(original_audio, noisy_audio)
                mse_after = calculate_mse(original_audio, cleaned_audio)
                snr_before = calculate_snr(original_audio, noisy_audio)
                snr_after = calculate_snr(original_audio, cleaned_audio)
                
                
                file_result = {
                    'filename': filename,
                    'mse_before': float(mse_before),
                    'mse_after': float(mse_after),
                    'snr_before': float(snr_before),
                    'snr_after': float(snr_after),
                    'mse_improvement_percent': float(((mse_before - mse_after) / mse_before) * 100),
                    'snr_improvement_db': float(snr_after - snr_before),
                    'sample_rate': int(sr),
                    'audio_length_seconds': float(len(original_audio) / sr)
                }
                
                
                results.append(file_result)
                
                # Her dosya için ayrı JSON kaydet
                json_filename = os.path.join(results_folder, f"analysis_{filename.replace('.wav', '.json')}")
                with open(json_filename, 'w', encoding='utf-8') as f:
                    json.dump(file_result, f, indent=2, ensure_ascii=False)
                
                # Görsel analiz - results/visualizations klasörüne kaydet
                plot_filename = os.path.join(results_folder, "visualizations", f"analysis_{filename.replace('.wav', '.png')}")
                create_analysis_plot(original_audio, noisy_audio, cleaned_audio, sr, plot_filename)
                
                # Temizlenmiş sesi results/cleaned_audio klasörüne kaydet
                output_filename = os.path.join(results_folder, "cleaned_audio", f"cleaned_{filename}")
                sf.write(output_filename, cleaned_audio, sr)
                
                print(f"  MSE: {mse_before:.6f} → {mse_after:.6f} (İyileşme: {((mse_before-mse_after)/mse_before)*100:.1f}%)")
                print(f"  SNR: {snr_before:.2f} dB → {snr_after:.2f} dB (İyileşme: {snr_after-snr_before:.2f} dB)")
                print()
    
    if results:
        
        avg_mse_improvement = np.mean([r['mse_improvement_percent'] for r in results])
        avg_snr_improvement = np.mean([r['snr_improvement_db'] for r in results])
        
        print("=== GENEL SONUÇLAR ===")
        print(f"Ortalama MSE İyileşmesi: {avg_mse_improvement:.1f}%")
        print(f"Ortalama SNR İyileşmesi: {avg_snr_improvement:.2f} dB")
        
        # En iyi ve en kötü performans
        best_snr = max(results, key=lambda x: x['snr_improvement_db'])
        worst_snr = min(results, key=lambda x: x['snr_improvement_db'])
        
        print(f"En iyi SNR iyileşmesi: {best_snr['filename']} ({best_snr['snr_improvement_db']:.2f} dB)")
        print(f"En düşük SNR iyileşmesi: {worst_snr['filename']} ({worst_snr['snr_improvement_db']:.2f} dB)")
        
        
        summary_results = {
            'summary_statistics': {
                'total_files_processed': len(results),
                'average_mse_improvement_percent': avg_mse_improvement,
                'average_snr_improvement_db': avg_snr_improvement,
                'best_performance': {
                    'filename': best_snr['filename'],
                    'snr_improvement_db': best_snr['snr_improvement_db']
                },
                'worst_performance': {
                    'filename': worst_snr['filename'],
                    'snr_improvement_db': worst_snr['snr_improvement_db']
                }
            },
            'file_list': [r['filename'] for r in results]
        }
        
        summary_json_filename = os.path.join(results_folder, "summary_analysis.json")
        with open(summary_json_filename, 'w', encoding='utf-8') as f:
            json.dump(summary_results, f, indent=2, ensure_ascii=False)
        
        print(f"\nTüm sonuçlar '{results_folder}' klasörüne kaydedildi:")
        print(f"  - Görsel analizler: {results_folder}/visualizations/")
        print(f"  - Temizlenmiş ses dosyaları: {results_folder}/cleaned_audio/")
        print(f"  - Her dosya için ayrı JSON analizi: {results_folder}/analysis_*.json")
        print(f"  - Genel özet analizi: {results_folder}/summary_analysis.json")

if __name__ == "__main__":
    main()