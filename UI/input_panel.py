import customtkinter as ctk
from PIL import Image
import os
from calendar_widget import CalendarApp


def create_input_widgets(self):
    """Membuat widget untuk panel input di sisi kiri dengan layout yang aman untuk Fullscreen."""
    # Main container tetap grid agar sticky nsew di main window
    input_frame = ctk.CTkFrame(self, fg_color="#FFFFFF", corner_radius=10)
    input_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")

    # 1. HEADER (LOGO & JAM)
    header_frame = ctk.CTkFrame(input_frame, fg_color="transparent")
    header_frame.pack(side="top", fill="x", padx=15, pady=(15, 5))

    try:
        current_dir = os.path.dirname(os.path.abspath(__file__))
        project_root = os.path.dirname(current_dir)
        logo_path = os.path.join(project_root, "Asset", "logo_sariwangi.png")
        self.logo_image = ctk.CTkImage(Image.open(logo_path), size=(70, 70))
        logo_label = ctk.CTkLabel(header_frame, image=self.logo_image, text="")
        logo_label.pack(side="left", anchor="nw")
    except: pass

    self.clock_label = ctk.CTkLabel(header_frame, text="", font=ctk.CTkFont(size=16, weight="bold"), text_color="#8B4513")
    self.clock_label.pack(side="right", anchor="ne", pady=(5, 0))

    # 2. TOMBOL AKSI (STICKY BOTTOM)
    button_frame = ctk.CTkFrame(input_frame, fg_color="#F9F9F9", corner_radius=10)
    button_frame.pack(side="bottom", fill="x", padx=20, pady=20)
    button_frame.grid_columnconfigure(0, weight=1)

    self.predict_button = ctk.CTkButton(button_frame, text="Prediksi", command=self.run_prediction, 
                                        height=50, fg_color="#8B4513", hover_color="#6B4F4F", 
                                        font=ctk.CTkFont(weight="bold", size=18))
    self.predict_button.grid(row=0, column=0, sticky="ew", pady=(10, 5), padx=10)

    sub_button_frame = ctk.CTkFrame(button_frame, fg_color="transparent")
    sub_button_frame.grid(row=1, column=0, sticky="ew", pady=(5, 10), padx=10)
    sub_button_frame.grid_columnconfigure((0, 1), weight=1)

    self.save_button = ctk.CTkButton(sub_button_frame, text="💾 Simpan", command=self.save_to_history, 
                                     height=40, fg_color="gray", state="disabled", 
                                     font=ctk.CTkFont(weight="bold", size=15))
    self.save_button.grid(row=0, column=0, sticky="ew", padx=(0, 5))

    self.reset_button = ctk.CTkButton(sub_button_frame, text="Reset", command=self.confirm_reset, 
                                      height=40, font=ctk.CTkFont(size=14, weight="bold"), 
                                      fg_color="#D3D3D3", text_color="black", state="disabled")
    self.reset_button.grid(row=0, column=1, sticky="ew", padx=(5, 0))

    # 3. KONTEN FORM (SCROLLABLE)
    content_container = ctk.CTkScrollableFrame(input_frame, fg_color="transparent")
    content_container.pack(side="top", fill="both", expand=True, padx=20, pady=10)
    content_container.grid_columnconfigure(0, weight=1)

    ctk.CTkLabel(content_container, text="Input Data Prediksi", font=ctk.CTkFont(size=26, weight="bold"), text_color="#6B4F4F").grid(row=0, column=0, sticky="ew", pady=(5, 15))

    self.input_fields = {
        "riwayatPenjualan": ("Riwayat Penjualan (Total)", "0"),
        "stokSisa": ("Stok Sisa Produk (Total)", "0"),
        "jumlahPelanggan": ("Jumlah Pelanggan (Total)", "0")
    }

    self.entries = {}
    fields_frame = ctk.CTkFrame(content_container, fg_color="transparent")
    fields_frame.grid(row=1, column=0, sticky="ew")
    fields_frame.grid_columnconfigure(0, weight=1)
    
    i = 0
    for key, (label_text, default_value) in self.input_fields.items():
        ctk.CTkLabel(fields_frame, text=label_text, anchor="w", font=ctk.CTkFont(size=15)).grid(row=i, column=0, pady=(5, 0), sticky="ew")
        i += 1
        
        if key == "stokSisa":
            # Input stok total dibuat readonly dan menampilkan placeholder otomatis
            entry = ctk.CTkEntry(fields_frame, height=40, font=ctk.CTkFont(size=14, weight="bold"), 
                                 placeholder_text="Terhitung Otomatis", text_color="#028A0F")
            vcmd = (self.register(self._on_stok_total_manual_edit), '%P')
            entry.configure(validate="key", validatecommand=vcmd)
        else:
            entry = ctk.CTkEntry(fields_frame, height=40, font=ctk.CTkFont(size=14))
            entry.bind("<FocusIn>", lambda event, e=entry, dv=default_value: self._on_entry_focus_in(event, e, dv))
            entry.bind("<FocusOut>", lambda event, e=entry, dv=default_value: self._on_entry_focus_out(event, e, dv))
            
        entry.grid(row=i, column=0, sticky="ew", pady=(0, 5))
        self.entries[key] = entry
        i += 1

    # Tanggal
    ctk.CTkLabel(fields_frame, text="Tanggal Prediksi", anchor="w", font=ctk.CTkFont(size=15)).grid(row=i, column=0, pady=(10, 0), sticky="ew")
    i += 1
    date_frame = ctk.CTkFrame(fields_frame, fg_color="transparent")
    date_frame.grid(row=i, column=0, sticky="ew", pady=(0, 10))
    date_frame.grid_columnconfigure(0, weight=1)
    i += 1
    self.date_entry = ctk.CTkEntry(date_frame, height=40, font=ctk.CTkFont(size=14))
    self.date_entry.grid(row=0, column=0, sticky="ew")
    self.date_entry.configure(state="readonly")
    self.calendar_button = ctk.CTkButton(date_frame, text="📅 Pilih", width=100, height=40, command=self.open_calendar, font=ctk.CTkFont(size=14))
    self.calendar_button.grid(row=0, column=1, padx=(10, 0))

    # Hari Khusus 
    self.hari_khusus_var = ctk.StringVar(value="Tidak")
    self.hari_khusus_switch = ctk.CTkSwitch(fields_frame, text="Hari Khusus (Event/Libur)", variable=self.hari_khusus_var, onvalue="Ya", offvalue="Tidak", font=ctk.CTkFont(size=15))
    self.hari_khusus_switch.grid(row=i, column=0, sticky="w", pady=(10, 10))
    i += 1

    # Metode Fuzzy
    ctk.CTkLabel(content_container, text="Metode Fuzzy", font=ctk.CTkFont(size=18, weight="bold")).grid(row=2, column=0, pady=(10, 5))
    self.metode_var = ctk.StringVar(value="Mamdani")
    metode_frame = ctk.CTkFrame(content_container, fg_color="transparent")
    metode_frame.grid(row=3, column=0, pady=(0, 15))
    ctk.CTkRadioButton(metode_frame, text="Mamdani", font=ctk.CTkFont(size=15), variable=self.metode_var, value="Mamdani").pack(side="left", padx=20)
    ctk.CTkRadioButton(metode_frame, text="Tsukamoto", font=ctk.CTkFont(size=15), variable=self.metode_var, value="Tsukamoto").pack(side="left", padx=20)


def open_calendar(self):
    cal_win = ctk.CTkToplevel(self)
    cal_win.title("Pilih Tanggal")
    cal_win.transient(self)
    cal_win.grab_set()
    cal_win.resizable(False, False)
    x, y = self.winfo_x() + (self.winfo_width() // 2) - 150, self.winfo_y() + (self.winfo_height() // 2) - 150
    cal_win.geometry(f"+{x}+{y}")
    cal_app = CalendarApp(cal_win, self.selected_date)
    self.wait_window(cal_win)
    if cal_app.selected_date:
        self.selected_date = cal_app.selected_date
        self.date_entry.configure(state="normal"); self.date_entry.delete(0, "end"); self.date_entry.insert(0, self._format_date_with_day(self.selected_date)); self.date_entry.configure(state="readonly")