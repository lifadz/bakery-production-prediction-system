import customtkinter as ctk
from tkinter import ttk, filedialog
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, HRFlowable
from reportlab.lib.pagesizes import legal, landscape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT
from reportlab.lib.units import mm
from datetime import datetime
import pandas as pd 

def create_riwayat_tab(self, tab):
    frame = ctk.CTkFrame(tab, fg_color="transparent")
    frame.pack(fill="both", expand=True, padx=10, pady=5)
    
    # Kontrol Filter
    controls_container = ctk.CTkFrame(frame, fg_color="transparent")
    controls_container.pack(fill="x", pady=(0, 10))
    
    filter_group_frame = ctk.CTkFrame(controls_container, fg_color="transparent")
    filter_group_frame.pack(fill="x")
    filter_group_frame.grid_columnconfigure((0, 1), weight=1)

    # 1. Filter Waktu
    time_filter_frame = ctk.CTkFrame(filter_group_frame, fg_color="#F0F0F0", border_width=1, border_color="gray80")
    time_filter_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 5))
    time_filter_frame.grid_columnconfigure(1, weight=1)
    
    ctk.CTkLabel(time_filter_frame, text="Filter Waktu", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, columnspan=2, pady=(5, 5))

    ctk.CTkLabel(time_filter_frame, text="Bulan:").grid(row=1, column=0, padx=(10, 5), pady=2, sticky='e')
    self.filter_bulan_var = ctk.StringVar(value="Semua")
    ctk.CTkOptionMenu(time_filter_frame, variable=self.filter_bulan_var, values=["Semua", "Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"], command=lambda _: self.apply_history_filter()).grid(row=1, column=1, padx=(0, 10), pady=2, sticky='ew')

    ctk.CTkLabel(time_filter_frame, text="Tahun:").grid(row=2, column=0, padx=(10, 5), pady=2, sticky='e')
    self.filter_tahun_var = ctk.StringVar(value="Semua")
    self.filter_tahun_menu = ctk.CTkOptionMenu(time_filter_frame, variable=self.filter_tahun_var, values=["Semua"], command=lambda _: self.apply_history_filter())
    self.filter_tahun_menu.grid(row=2, column=1, padx=(0, 10), pady=2, sticky='ew')

    # 2. Filter Atribut
    attr_filter_frame = ctk.CTkFrame(filter_group_frame, fg_color="#F0F0F0", border_width=1, border_color="gray80")
    attr_filter_frame.grid(row=0, column=1, sticky="nsew", padx=(5, 0))
    attr_filter_frame.grid_columnconfigure(1, weight=1)
    
    ctk.CTkLabel(attr_filter_frame, text="Filter Atribut & Urutan", font=ctk.CTkFont(weight="bold")).grid(row=0, column=0, columnspan=2, pady=(5, 5))

    ctk.CTkLabel(attr_filter_frame, text="Metode:").grid(row=1, column=0, padx=(10, 5), pady=2, sticky='e')
    self.filter_metode_var = ctk.StringVar(value="Semua")
    ctk.CTkOptionMenu(attr_filter_frame, variable=self.filter_metode_var, values=["Semua", "Mamdani", "Tsukamoto"], command=lambda _: self.apply_history_filter()).grid(row=1, column=1, padx=(0, 10), pady=2, sticky='ew')

    ctk.CTkLabel(attr_filter_frame, text="Jenis Hari:").grid(row=2, column=0, padx=(10, 5), pady=2, sticky='e')
    self.filter_jenis_hari_var = ctk.StringVar(value="Semua")
    ctk.CTkOptionMenu(attr_filter_frame, variable=self.filter_jenis_hari_var, values=["Semua", "Hari Kerja", "Akhir Pekan"], command=lambda _: self.apply_history_filter()).grid(row=2, column=1, padx=(0, 10), pady=2, sticky='ew')

    ctk.CTkLabel(attr_filter_frame, text="Hari Khusus:").grid(row=3, column=0, padx=(10, 5), pady=2, sticky='e')
    self.filter_khusus_var = ctk.StringVar(value="Semua")
    ctk.CTkOptionMenu(attr_filter_frame, variable=self.filter_khusus_var, values=["Semua", "Ya", "Tidak"], command=lambda _: self.apply_history_filter()).grid(row=3, column=1, padx=(0, 10), pady=2, sticky='ew')

    ctk.CTkLabel(attr_filter_frame, text="Urutkan:").grid(row=4, column=0, padx=(10, 5), pady=2, sticky='e')
    self.filter_sort_var = ctk.StringVar(value="Terbaru")
    ctk.CTkOptionMenu(attr_filter_frame, variable=self.filter_sort_var, values=["Terbaru", "Hasil Tertinggi", "Hasil Terendah"], command=lambda _: self.apply_history_filter()).grid(row=4, column=1, padx=(0, 10), pady=2, sticky='ew')
    
    # Tombol Aksi
    btn_frame = ctk.CTkFrame(frame, fg_color="transparent")
    btn_frame.pack(fill="x", pady=(10, 5))
    
    self.reset_filter_button = ctk.CTkButton(btn_frame, text="Reset Filter", command=self.reset_history_filter, width=120, state="disabled")
    self.reset_filter_button.pack(side="left")
    
    ctk.CTkButton(btn_frame, text="Hapus Data", command=self.toggle_delete_mode, fg_color="#c9302c", hover_color="#a92824", width=100).pack(side="right", padx=5)
    
    # --- REVISI: Tombol Export PDF & Excel ---
    # PDF
    ctk.CTkButton(btn_frame, text="PDF", command=self.export_to_pdf, fg_color="#028A0F", hover_color="#016A0B", width=80).pack(side="right", padx=5)
    # Excel
    ctk.CTkButton(btn_frame, text="Excel", command=self.export_to_excel, fg_color="#217346", hover_color="#1e6b3e", width=80).pack(side="right", padx=5)
    # Label 'Export'
    ctk.CTkLabel(btn_frame, text="Export:", font=ctk.CTkFont(weight="bold")).pack(side="right", padx=(10, 0))
    
    # Tombol Konfirmasi Hapus (Hidden Awal)
    self.delete_controls = ctk.CTkFrame(frame, fg_color="transparent")
    ctk.CTkButton(self.delete_controls, text="Konfirmasi Hapus", command=self.confirm_and_delete_selected, fg_color="#c9302c", hover_color="#a92824").pack(side="right")
    ctk.CTkButton(self.delete_controls, text="Batal", command=self.toggle_delete_mode, fg_color="gray").pack(side="right", padx=5)

    # --- TABEL RIWAYAT (Dinamis - TAMPILAN LEBIH BERSIH) ---
    base_cols = ['tanggal', 'riwayat', 'stok_total', 'pelanggan', 'hari', 'khusus', 'metode', 'hasil']
    roti_keys = ["Kerang", "Croisan", "Kelapa", "Garing", "Tawar", "Sisir", "Baglen", "K.Merah", "K.Ijo", "Buaya", "Unyil"]
    
    output_cols = [f"out_{k}" for k in roti_keys]
    
    all_cols = base_cols + output_cols 
    
    self.riwayat_tree = ttk.Treeview(frame, columns=all_cols, show='headings', height=15)
    
    h_scroll = ttk.Scrollbar(frame, orient="horizontal", command=self.riwayat_tree.xview)
    self.riwayat_tree.configure(xscrollcommand=h_scroll.set)
    h_scroll.pack(side="bottom", fill="x")
    self.riwayat_tree.pack(fill="both", expand=True)
    
    headers = {
        'tanggal': 'Tanggal', 
        'riwayat': 'Riwayat Penjualan', 
        'stok_total': 'Stok Sisa', 
        'pelanggan': 'Pelanggan',
        'hari': 'Jenis Hari', 
        'khusus': 'Hari Khusus/Event', 
        'metode': 'Metode', 
        'hasil': 'Total Prediksi Produksi'
    }
    
    # Konfigurasi lebar kolom agar muat teks panjang
    col_widths = {
        'tanggal': 130,
        'riwayat': 130,
        'stok_total': 80,
        'pelanggan': 90,
        'hari': 100,
        'khusus': 130,
        'metode': 90,
        'hasil': 160
    }
    
    for col in all_cols:
        txt = headers.get(col, col)
        if col.startswith("out_"): txt = f"{col[4:]}"
        self.riwayat_tree.heading(col, text=txt, anchor="center")
        
        # Atur lebar kolom custom jika ada, else default 75
        width = col_widths.get(col, 75)
        self.riwayat_tree.column(col, width=width, anchor="center", stretch=False)
    
    self.riwayat_tree.column('tanggal', width=130, stretch=False)
    self.riwayat_tree.column('metode', width=90, stretch=False)
    
    self.riwayat_tree.bind('<Button-1>', self.on_tree_click)
    self.riwayat_tree.bind('<<TreeviewSelect>>', self.on_history_select)

def apply_history_filter(self):
    bulan_map = {"Januari": 1, "Februari": 2, "Maret": 3, "April": 4, "Mei": 5, "Juni": 6, "Juli": 7, "Agustus": 8, "September": 9, "Oktober": 10, "November": 11, "Desember": 12}
    
    selected_bulan = self.filter_bulan_var.get()
    selected_tahun = self.filter_tahun_var.get()
    selected_metode = self.filter_metode_var.get()
    selected_hari = self.filter_jenis_hari_var.get()
    selected_khusus = self.filter_khusus_var.get()
    selected_sort = self.filter_sort_var.get()

    data = list(self.prediction_history)

    if selected_bulan != "Semua":
        data = [i for i in data if i['datetime'].month == bulan_map[selected_bulan]]
    if selected_tahun != "Semua":
        data = [i for i in data if i['datetime'].year == int(selected_tahun)]
    if selected_metode != "Semua":
        data = [i for i in data if i['data'][6] == selected_metode]
    if selected_hari != "Semua":
        data = [i for i in data if i['data'][4] == selected_hari]
    if selected_khusus != "Semua":
        data = [i for i in data if i['data'][5] == selected_khusus]

    if selected_sort == "Hasil Tertinggi":
        data.sort(key=lambda x: float(x['data'][7]), reverse=True)
    elif selected_sort == "Hasil Terendah":
        data.sort(key=lambda x: float(x['data'][7]))
    else:
        data.sort(key=lambda x: x['datetime'], reverse=True)
        
    for item in self.riwayat_tree.get_children(): self.riwayat_tree.delete(item)
    
    for item in data:
        full_data = item['data']
        display_values = list(full_data[:8]) + list(full_data[19:])
        
        char = "☑" if item['id'] in self.selected_for_deletion else ""
        self.riwayat_tree.insert('', 'end', iid=item['id'], values=display_values, text=char)
    
    self._update_reset_filter_button_state()

def reset_history_filter(self):
    self.filter_bulan_var.set("Semua")
    self.filter_tahun_var.set("Semua")
    self.filter_metode_var.set("Semua")
    self.filter_jenis_hari_var.set("Semua")
    self.filter_khusus_var.set("Semua")
    self.filter_sort_var.set("Terbaru")
    self.apply_history_filter()

def update_year_filter_options(self):
    current = self.filter_tahun_var.get()
    years = sorted(list(set(i['datetime'].year for i in self.prediction_history)), reverse=True) if self.prediction_history else []
    opts = ["Semua"] + [str(y) for y in years]
    self.filter_tahun_menu.configure(values=opts)
    if current not in opts: self.filter_tahun_var.set("Semua")

def toggle_delete_mode(self):
    self.delete_mode = not self.delete_mode
    self.selected_for_deletion.clear()
    
    if self.delete_mode:
        self.delete_controls.pack(fill="x", pady=(0, 10))
        self.riwayat_tree.configure(show="tree headings")
        self.riwayat_tree.heading("#0", text="✔")
    else:
        self.delete_controls.pack_forget()
        self.riwayat_tree.configure(show="headings")
        self.riwayat_tree.heading("#0", text="")
    self.apply_history_filter()

def on_tree_click(self, event):
    if not self.delete_mode: return
    region = self.riwayat_tree.identify("region", event.x, event.y)
    if region == "#0":
        item_id = self.riwayat_tree.identify_row(event.y)
        if item_id:
            if item_id in self.selected_for_deletion:
                self.selected_for_deletion.remove(item_id)
                self.riwayat_tree.item(item_id, text="☐")
            else:
                self.selected_for_deletion.add(item_id)
                self.riwayat_tree.item(item_id, text="☑")

def confirm_and_delete_selected(self):
    if not self.selected_for_deletion:
        self.show_error_popup("Tidak ada data dipilih.")
        return
    
    popup = ctk.CTkToplevel(self)
    popup.title("Konfirmasi")
    popup.geometry("300x150")
    ctk.CTkLabel(popup, text=f"Hapus {len(self.selected_for_deletion)} data?", font=ctk.CTkFont(size=14)).pack(pady=20)
    ctk.CTkButton(popup, text="Ya", command=lambda: [self.execute_deletion(), popup.destroy()], fg_color="#d9534f").pack(side="left", padx=20)
    ctk.CTkButton(popup, text="Batal", command=popup.destroy, fg_color="gray").pack(side="right", padx=20)

def execute_deletion(self):
    self.prediction_history = [i for i in self.prediction_history if i['id'] not in self.selected_for_deletion]
    self.save_history_to_json()
    self.toggle_delete_mode()
    self.update_year_filter_options()
    self.apply_history_filter()

def on_history_select(self, event):
    if self.delete_mode: return
    sel = self.riwayat_tree.selection()
    if sel: self.load_and_reanalyze_history(sel[0])

def export_to_pdf(self):
    items = self.riwayat_tree.get_children()
    if not items: 
        self.show_error_popup("Tidak ada data untuk diekspor.")
        return
    
    filepath = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")])
    if not filepath: return
    
    # --- SETUP HALAMAN (LEGAL LANDSCAPE - WIDE) ---
    doc = SimpleDocTemplate(filepath, pagesize=landscape(legal), 
                            topMargin=15*mm, bottomMargin=15*mm, 
                            leftMargin=10*mm, rightMargin=10*mm)
    
    data_export = [self.riwayat_tree.item(i)['values'] for i in items]
    
    short_roti_names = ["Kerang", "Crois", "Kelapa", "Garing", "Tawar", "Sisir", "Baglen", "K.<br/>Merah", "K.<br/>Ijo", "Buaya", "Unyil"]
    
    # Header Utama (Nama Panjang)
    header_list = [
        'Tanggal', 
        'Riwayat Penjualan', 
        'Stok Sisa', 
        'Pelanggan', 
        'Jenis Hari', 
        'Hari Khusus/Event', 
        'Metode', 
        'Total Prediksi Produksi'
    ]
    header_list += short_roti_names
    
    # Styling Header Row 
    header_style = ParagraphStyle(name='Header', fontName='Helvetica-Bold', fontSize=7, textColor=colors.white, alignment=TA_CENTER)
    header_row = [Paragraph(h, header_style) for h in header_list]
    
    data = [header_row] + data_export
    
    # HITUNG UKURAN KOLOM OTOMATIS
    page_width_available = landscape(legal)[0] - (20*mm)
    
    col_ratios = [1.6, 1.5, 0.9, 1.35, 1.1, 1.6, 0.9, 1.9] + [0.8] * 11
    total_ratio = sum(col_ratios)
    col_widths = [(r / total_ratio) * page_width_available for r in col_ratios]
    
    t = Table(data, colWidths=col_widths, repeatRows=1)
    
    style = TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#8B4513")),
        ('ALIGN', (0,0), (-1,0), 'CENTER'),
        ('VALIGN', (0,0), (-1,0), 'MIDDLE'),
        ('TOPPADDING', (0,0), (-1,0), 10),
        ('BOTTOMPADDING', (0,0), (-1,0), 10),
        
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.HexColor("#FFF8DC"), colors.white]), 
        ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
        ('FONTSIZE', (0,1), (-1,-1), 7), 
        ('ALIGN', (0,1), (-1,-1), 'CENTER'),
        ('VALIGN', (0,1), (-1,-1), 'MIDDLE'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('BOX', (0,0), (-1,-1), 1, colors.HexColor("#8B4513")),
    ])
    t.setStyle(style)
    
    # KOP SURAT (HEADER HALAMAN)
    styles = getSampleStyleSheet()
    
    title_text = Paragraph("SARIWANGI BAKERY & COFFEE SHOP", 
                      ParagraphStyle(
                          'Title', 
                          parent=styles['Normal'], 
                          fontName='Helvetica-Bold', 
                          fontSize=24, 
                          textColor=colors.HexColor("#8B4513"), 
                          alignment=TA_CENTER, 
                          spaceAfter=10, 
                          leading=28
                      ))
    
    report_title = Paragraph("LAPORAN RIWAYAT PRODUKSI", 
                      ParagraphStyle(
                          'RepTitle', 
                          parent=styles['Normal'], 
                          fontName='Helvetica-Bold', 
                          fontSize=16, 
                          textColor=colors.black, 
                          alignment=TA_CENTER, 
                          spaceAfter=8
                      ))
    
    # JUDUL PERIODE DINAMIS
    bulan = self.filter_bulan_var.get()
    tahun = self.filter_tahun_var.get()
    
    periode_label = "Periode: Semua Data Historis"
    if bulan != "Semua" and tahun != "Semua":
        periode_label = f"Periode: {bulan} {tahun}"
    elif tahun != "Semua":
        periode_label = f"Periode: Tahun {tahun}"
    elif bulan != "Semua":
        periode_label = f"Periode: Bulan {bulan}"
    
    meta_style = ParagraphStyle(
        'Meta', 
        parent=styles['Normal'], 
        fontName='Helvetica', 
        fontSize=11, 
        alignment=TA_CENTER, 
        textColor=colors.darkgray,
        spaceAfter=15 
    )
    meta_info = Paragraph(f"{periode_label}  |  Dicetak pada: {datetime.now().strftime('%d %B %Y %H:%M')}", meta_style)
    
    hr = HRFlowable(
        width="100%", 
        thickness=3, 
        color=colors.HexColor("#8B4513"), 
        spaceBefore=5, 
        spaceAfter=25 
    )
    
    story = [title_text, report_title, meta_info, hr, t]
    
    try:
        doc.build(story)
        self.show_error_popup(f"Export PDF Berhasil!\nDisimpan di: {filepath}")
    except Exception as e:
        self.show_error_popup(f"Gagal Export PDF: {str(e)}")

def export_to_excel(self):
    """Fungsi baru untuk ekspor data ke file Excel (.xlsx)"""
    items = self.riwayat_tree.get_children()
    if not items:
        self.show_error_popup("Tidak ada data untuk diekspor.")
        return

    filepath = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel Files", "*.xlsx")])
    if not filepath: return

    try:
        # Ambil data dari treeview
        data_rows = [self.riwayat_tree.item(i)['values'] for i in items]
        
        # Header kolom
        roti_names = ["Kerang", "Croisan", "Kelapa", "Garing", "Tawar", "Sisir", "Baglen", "K.Merah", "K.Ijo", "Buaya", "Unyil"]
        headers = [
            'Tanggal', 'Riwayat Penjualan', 'Stok Sisa', 'Pelanggan', 
            'Jenis Hari', 'Hari Khusus/Event', 'Metode', 'Total Prediksi Produksi'
        ] + roti_names

        # Buat DataFrame
        df = pd.DataFrame(data_rows, columns=headers)
        
        # Simpan ke Excel
        df.to_excel(filepath, index=False, sheet_name="Riwayat Produksi")
        
        self.show_error_popup(f"Export Excel Berhasil!\nDisimpan di: {filepath}")
        
    except Exception as e:
        self.show_error_popup(f"Gagal Export Excel: {str(e)}")