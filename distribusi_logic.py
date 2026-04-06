import numpy as np

def calculate_distribution(total_prediksi, stok_sisa_per_jenis, proporsi_dasar):
    
    # 1. Normalisasi data stok sisa
    stok_sisa_norm = {}
    for jenis in proporsi_dasar.keys():
        stok_sisa_norm[jenis] = stok_sisa_per_jenis.get(jenis, 0)

    total_stok = sum(stok_sisa_norm.values())
    distribusi_final = {}
    
    if total_stok == 0:
        # Mode Manual/Fallback: Jika semua stok kosong, maka gunakan proporsi asli
        for jenis, prop in proporsi_dasar.items():
            distribusi_final[jenis] = round(prop * total_prediksi)
    else:
        # Mode Adaptif Stabil
        skor_mentah = {}
        
        # NILAI KONSTANTA PENYEIMBANG (Smoothing Factor)
        # Angka 15 ini menjaga agar pembagi tidak terlalu kecil saat stok mendekati nol.
        # Ini berlaku untuk semua jenis roti di dalam loop di bawah.
        konstanta_halus = 15 

        for jenis, prop in proporsi_dasar.items():
            # Faktor Stok dihitung untuk SETIAP jenis roti
            # Rumus: 1 / (stok_roti_ini + konstanta)
            faktor_stok = 1.0 / (stok_sisa_norm[jenis] + konstanta_halus)
            
            # Skor mentah menggabungkan prioritas dasar dan faktor stok sisa
            skor_mentah[jenis] = prop * faktor_stok
        
        # Normalisasi skor (agar total persentase kembali jadi 100%)
        total_skor_mentah = sum(skor_mentah.values())
        if total_skor_mentah == 0: total_skor_mentah = 1
        
        proporsi_final = {jenis: skor / total_skor_mentah for jenis, skor in skor_mentah.items()}
        
        for jenis, prop in proporsi_final.items():
            # Hitung jumlah produksi per jenis berdasarkan proporsi baru
            distribusi_final[jenis] = round(prop * total_prediksi)

    # 3. Penyeimbangan Akhir (Pembulatan)
    # Memastikan total distribusi per jenis sama persis dengan total prediksi fuzzy
    total_dihitung = sum(distribusi_final.values())
    selisih = round(total_prediksi) - total_dihitung
    
    if selisih != 0 and distribusi_final:
        # Masukkan selisih pembulatan ke item dengan alokasi terbesar
        kunci_terbesar = max(distribusi_final, key=distribusi_final.get)
        distribusi_final[kunci_terbesar] += selisih
        if distribusi_final[kunci_terbesar] < 0:
             distribusi_final[kunci_terbesar] = 0
    
    return distribusi_final