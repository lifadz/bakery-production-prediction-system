import customtkinter as ctk


def populate_info_frame(self, parent_frame):
    """Mengisi konten ke dalam frame informasi."""
    parent_frame.grid_columnconfigure(0, weight=1)
    parent_frame.grid_rowconfigure(1, weight=1)

    top_bar = ctk.CTkFrame(parent_frame, fg_color="transparent")
    top_bar.grid(row=0, column=0, sticky="ew", padx=20, pady=(20, 10))

    back_button = ctk.CTkButton(top_bar, text="< Kembali ke Menu Utama",
                                command=self.toggle_info_view, fg_color="gray60", hover_color="gray50")
    back_button.pack(side="left")

    scroll_frame = ctk.CTkScrollableFrame(
        parent_frame, fg_color="#FFFFFF", corner_radius=10)
    scroll_frame.grid(row=1, column=0, sticky="nsew",
                      padx=20, pady=(0, 20))

    font_h1 = ctk.CTkFont(family="Calibri", size=24, weight="bold")
    font_h2 = ctk.CTkFont(family="Calibri", size=18, weight="bold")
    font_body = ctk.CTkFont(family="Calibri", size=16)
    font_body_italic = ctk.CTkFont(
        family="Calibri", size=16, slant="italic")

    def add_separator(parent):
        ctk.CTkFrame(parent, height=1, fg_color="gray80").pack(
            fill="x", pady=15, padx=10)

    content_wrapper = ctk.CTkFrame(scroll_frame, fg_color="transparent")
    content_wrapper.pack(fill="both", expand=True, padx=15, pady=15)

    ctk.CTkLabel(content_wrapper, text="Tentang Aplikasi Prediksi Roti", font=font_h1,
                 text_color="#6B4F4F", anchor="w").pack(fill="x", pady=(5, 5))
    ctk.CTkLabel(content_wrapper, text="Sariwangi Bakery & Coffee Shop", font=ctk.CTkFont(family="Calibri", size=20, weight="bold", slant="italic"),
                 text_color="#8B4513", anchor="w").pack(fill="x", pady=(0, 10))

    ctk.CTkLabel(content_wrapper, text="Aplikasi ini menggunakan Logika Fuzzy untuk memprediksi jumlah produksi roti yang optimal berdasarkan data historis.",
                 font=font_body, wraplength=750, justify="left", anchor="w").pack(fill="x", pady=(0, 10))
    add_separator(content_wrapper)

    ctk.CTkLabel(content_wrapper, text="1. Apa itu Logika Fuzzy?",
                 font=font_h2, anchor="w").pack(fill="x", pady=(5, 5))
    ctk.CTkLabel(content_wrapper, text="Logika fuzzy adalah cabang dari kecerdasan buatan yang meniru cara manusia berpikir. Alih-alih menggunakan logika 'benar' atau 'salah' (1 atau 0), logika fuzzy menggunakan 'derajat kebenaran'. Nilai derajat kebenaran ini berada pada rentang 0 hingga 1, sehingga suatu kondisi tidak hanya dinyatakan mutlak benar atau salah, melainkan bisa berada di antara keduanya. Dengan konsep ini, logika fuzzy lebih mampu menggambarkan ketidakpastian maupun kondisi yang tidak presisi.",
                 font=font_body, wraplength=750, justify="left", anchor="w").pack(fill="x", pady=(0, 5))
    ctk.CTkLabel(content_wrapper, text="Contoh: Suhu ruangan tidak hanya 'dingin' atau 'panas', tetapi bisa jadi 'agak dingin', 'hangat', atau 'sangat panas'. Logika fuzzy merepresentasikan konsep-konsep ini secara matematis untuk membuat keputusan yang lebih manusiawi.",
                 font=font_body_italic, wraplength=750, justify="left", anchor="w").pack(fill="x", pady=(0, 10), padx=(10, 0))
    add_separator(content_wrapper)

    ctk.CTkLabel(content_wrapper, text="2. Apa itu Fuzzy Inference System (FIS)?",
                 font=font_h2, anchor="w").pack(fill="x", pady=(5, 5))
    ctk.CTkLabel(content_wrapper, text="FIS adalah kerangka kerja yang menggunakan teori himpunan fuzzy untuk memetakan input (misalnya, data penjualan) ke output (misalnya, jumlah produksi). Proses ini terdiri dari Fuzzifikasi, Inferensi (evaluasi aturan), dan Defuzzifikasi. Aplikasi ini menyediakan dua metode FIS populer:",
                 font=font_body, wraplength=750, justify="left", anchor="w").pack(fill="x", pady=(0, 15))

    ctk.CTkLabel(content_wrapper, text="a) FIS Mamdani", font=ctk.CTkFont(
        family="Calibri", size=17, weight="bold"), anchor="w").pack(fill="x", padx=(10, 0))
    ctk.CTkLabel(content_wrapper, text="• Konsep: Metode yang paling intuitif. Output dari setiap aturan adalah sebuah himpunan fuzzy (berbentuk area).",
                 font=font_body, wraplength=730, justify="left", anchor="w").pack(fill="x", pady=(2, 2), padx=(20, 0))
    ctk.CTkLabel(content_wrapper, text="• Proses: Semua area output dari aturan yang aktif digabungkan menjadi satu area besar. Hasil akhirnya adalah titik tengah (centroid) dari area gabungan tersebut.",
                 font=font_body, wraplength=730, justify="left", anchor="w").pack(fill="x", pady=(2, 2), padx=(20, 0))
    ctk.CTkLabel(content_wrapper, text="• Kelebihan: Sangat mudah dipahami karena merepresentasikan pengetahuan ahli secara visual dan alami.",
                 font=font_body, wraplength=730, justify="left", anchor="w").pack(fill="x", pady=(2, 15), padx=(20, 0))

    ctk.CTkLabel(content_wrapper, text="b) FIS Tsukamoto", font=ctk.CTkFont(
        family="Calibri", size=17, weight="bold"), anchor="w").pack(fill="x", padx=(10, 0))
    ctk.CTkLabel(content_wrapper, text="• Konsep: Output dari setiap aturan adalah sebuah nilai tegas/crisp (angka pasti), bukan area.",
                 font=font_body, wraplength=730, justify="left", anchor="w").pack(fill="x", pady=(2, 2), padx=(20, 0))
    ctk.CTkLabel(content_wrapper, text="• Proses: Hasil akhir dihitung sebagai rata-rata terbobot (weighted average) dari semua nilai tegas yang dihasilkan oleh aturan-aturan yang aktif.",
                 font=font_body, wraplength=730, justify="left", anchor="w").pack(fill="x", pady=(2, 2), padx=(20, 0))
    ctk.CTkLabel(content_wrapper, text="• Kelebihan: Komputasi lebih sederhana dan cepat dibandingkan menghitung centroid pada metode Mamdani.",
                 font=font_body, wraplength=730, justify="left", anchor="w").pack(fill="x", pady=(2, 10), padx=(20, 0))
    add_separator(content_wrapper)

    ctk.CTkLabel(content_wrapper, text="3. Cara Menggunakan Aplikasi",
                 font=font_h2, anchor="w").pack(fill="x", pady=(5, 10))
    ctk.CTkLabel(content_wrapper, text="1. Input Data: Masukkan nilai untuk Riwayat Penjualan, Stok Sisa, dan Jumlah Pelanggan pada panel kiri. Pastikan nilai berada dalam rentang yang valid.",
                 font=font_body, wraplength=750, justify="left", anchor="w").pack(fill="x", pady=2, padx=(10, 0))
    ctk.CTkLabel(content_wrapper, text="2. Pilih Jenis Hari: Tentukan apakah prediksi untuk 'Hari Kerja' atau 'Akhir Pekan'.",
                 font=font_body, wraplength=750, justify="left", anchor="w").pack(fill="x", pady=2, padx=(10, 0))
    ctk.CTkLabel(content_wrapper, text="3. Pilih Metode: Pilih antara metode inferensi Mamdani atau Tsukamoto.",
                 font=font_body, wraplength=750, justify="left", anchor="w").pack(fill="x", pady=2, padx=(10, 0))
    ctk.CTkLabel(content_wrapper, text="4. Prediksi: Klik tombol 'Prediksi' untuk menjalankan perhitungan.",
                 font=font_body, wraplength=750, justify="left", anchor="w").pack(fill="x", pady=2, padx=(10, 0))
    ctk.CTkLabel(content_wrapper, text="5. Analisis Hasil:",
                 font=font_body, wraplength=750, justify="left", anchor="w").pack(fill="x", pady=(10, 2), padx=(10, 0))
    ctk.CTkLabel(content_wrapper, text="   - Visualisasi: Lihat grafik fungsi keanggotaan input dan output.",
                 font=font_body, wraplength=750, justify="left", anchor="w").pack(fill="x", pady=2, padx=(20, 0))
    ctk.CTkLabel(content_wrapper, text="   - Detail Inferensi: Pelajari langkah-langkah perhitungan fuzzy secara rinci.",
                 font=font_body, wraplength=750, justify="left", anchor="w").pack(fill="x", pady=2, padx=(20, 0))
    ctk.CTkLabel(content_wrapper, text="   - Riwayat: Lihat daftar prediksi yang telah Anda lakukan.",
                 font=font_body, wraplength=750, justify="left", anchor="w").pack(fill="x", pady=2, padx=(20, 0))
