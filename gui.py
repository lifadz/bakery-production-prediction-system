import customtkinter as ctk
from tkinter import ttk
from datetime import datetime, date, timedelta
import textwrap
import json
import uuid
import os
import numpy as np
import functools 

from fuzzy_config import FUZZY_SYSTEM
from fuzzy_logic import FuzzyPredictor
from distribusi_logic import calculate_distribution

from UI.input_panel import create_input_widgets, open_calendar
from UI.visualisasi import create_visualisasi_tab, switch_view, plot_single_input, plot_output_mamdani, show_tsukamoto_message_on_plot
from UI.inferensi_tab import create_inferensi_tab, update_inference_details_tab
from UI.riwayat_tab import create_riwayat_tab, apply_history_filter, reset_history_filter, update_year_filter_options, toggle_delete_mode, on_tree_click, confirm_and_delete_selected, execute_deletion, export_to_pdf, on_history_select, export_to_excel
from UI.info_panel import populate_info_frame


class RotiApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Sariwangi Bakery & Coffee Shop - Prediksi Produksi")
        
        # OPTIMASI FULL SCREEN
        self.after(0, lambda: self.state('zoomed'))
        self.geometry("1600x900") 

        ctk.set_appearance_mode("Light")
        self.configure(fg_color="#FDF5E6")

        script_dir = os.path.dirname(os.path.realpath(__file__))
        self.history_file = os.path.join(script_dir, "prediction_history.json")

        self.proporsi_dasar = {
            "Roti Kerang": 0.09, "Roti Croisan": 0.09, "Kelapa Parut": 0.09, "Roti Garing": 0.09,
            "Roti Tawar": 0.10, "Roti Sisir": 0.09, "Roti Baglen": 0.09, "Roti Kacang Merah": 0.09,
            "Roti Kacang Ijo": 0.09, "Buaya": 0.09, "Roti Unyil": 0.09
        }
        self.jenis_roti_keys = list(self.proporsi_dasar.keys())

        self.load_history_from_json()
        self.last_prediction_result = None
        self.fuzzy_predictor = FuzzyPredictor(FUZZY_SYSTEM)
        
        self.delete_mode = False
        self.selected_for_deletion = set()
        self.prepared_data_to_save = None
        self.placeholder_color = "gray50"
        
        # Binding Method UI
        self.create_input_widgets = create_input_widgets.__get__(self)
        self.open_calendar = open_calendar.__get__(self)
        self.create_visualisasi_tab = create_visualisasi_tab.__get__(self)
        self.switch_view = switch_view.__get__(self)
        self.plot_single_input = plot_single_input.__get__(self)
        self.plot_output_mamdani = plot_output_mamdani.__get__(self)
        self.show_tsukamoto_message_on_plot = show_tsukamoto_message_on_plot.__get__(self)
        self.create_inferensi_tab = create_inferensi_tab.__get__(self)
        self.update_inference_details_tab = update_inference_details_tab.__get__(self)
        self.create_riwayat_tab = create_riwayat_tab.__get__(self)
        self.apply_history_filter = apply_history_filter.__get__(self)
        self.reset_history_filter = reset_history_filter.__get__(self)
        self.update_year_filter_options = update_year_filter_options.__get__(self)
        self.toggle_delete_mode = toggle_delete_mode.__get__(self)
        self.on_tree_click = on_tree_click.__get__(self)
        self.on_history_select = on_history_select.__get__(self)
        self.confirm_and_delete_selected = confirm_and_delete_selected.__get__(self)
        self.execute_deletion = execute_deletion.__get__(self)
        self.export_to_pdf = export_to_pdf.__get__(self)
        self.export_to_excel = export_to_excel.__get__(self)
        self.populate_info_frame = populate_info_frame.__get__(self)

        self.stok_per_jenis_entries = {}
        self.selected_date = date.today()
        
        # KONFIGURASI Main Grid
        self.grid_columnconfigure(0, weight=0, minsize=500)
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
        
        self.create_input_widgets()
        self.create_output_widgets()

        self.ignore_manual_validation = False
        self.reset_ui() 
        self._update_clock()
        self.update_year_filter_options()
        self.apply_history_filter()
        self.protocol("WM_DELETE_WINDOW", self.confirm_exit)

    def _lock_inputs(self):
        for entry in self.entries.values(): entry.configure(state="disabled")
        for entry in self.stok_per_jenis_entries.values(): entry.configure(state="disabled")
        self.calendar_button.configure(state="disabled")
        self.hari_khusus_switch.configure(state="disabled")
        self.predict_button.configure(state="disabled")
        self.clear_stok_jenis_button.configure(state="disabled")
    
    def _unlock_inputs(self):
        for key, entry in self.entries.items():
            if key != "stokSisa": entry.configure(state="normal")
        for entry in self.stok_per_jenis_entries.values(): entry.configure(state="normal")
        self.calendar_button.configure(state="normal")
        self.hari_khusus_switch.configure(state="normal")
        self.predict_button.configure(state="normal")
        self.clear_stok_jenis_button.configure(state="normal")

    def _on_stok_jenis_edit(self, event=None):
        """Update otomatis Stok Total di panel kiri berdasarkan rincian jenis."""
        total_stok_jenis = 0
        try:
            for entry in self.stok_per_jenis_entries.values():
                val_str = entry.get()
                if val_str and val_str != "0":
                    total_stok_jenis += float(val_str)
            
            # Update kotak total stok sisa (Readonly)
            entry_total = self.entries['stokSisa']
            self.ignore_manual_validation = True 
            entry_total.configure(state="normal")
            entry_total.delete(0, 'end')
            
            if total_stok_jenis > 0:
                entry_total.insert(0, f"{total_stok_jenis:.0f}")
            
            entry_total.configure(state="readonly")
            self.ignore_manual_validation = False
        except ValueError:
            pass

    def _on_stok_total_manual_edit(self, P):
        """Mencegah perubahan manual pada kolom Stok Sisa Total."""
        return self.ignore_manual_validation 

    def _clear_stok_jenis_entries(self):
        for entry in self.stok_per_jenis_entries.values():
            entry.delete(0, 'end') 
            self._on_entry_focus_out(None, entry, "0")
        self._on_stok_jenis_edit()

    def run_prediction(self):
        try:
            inputs = {}
            for key, entry in self.entries.items():
                val_str = entry.get()
                if key == "riwayatPenjualan" or key == "jumlahPelanggan":
                    _, default = self.input_fields[key]
                    inputs[key] = float(val_str) if val_str != default else float(default)
                else: 
                    # Stok Sisa (diambil dari kotak readonly)
                    inputs[key] = float(val_str) if val_str else 0.0

            day_of_week = self.selected_date.weekday()
            inputs['jenisHari'] = 3.0 if day_of_week <= 4 else 6.5
            inputs['hariKhusus'] = 1.0 if self.hari_khusus_var.get() == "Ya" else 0.0

            for key, val in inputs.items():
                r = self.fuzzy_predictor.config['inputs'][key]['range']
                if not (r[0] <= val <= r[1]):
                    self.show_error_popup(f"Input {self.fuzzy_predictor.config['inputs'][key]['name']} harus antara {r[0]} dan {r[1]}.")
                    return
            
            stok_per_jenis = {k: float(e.get() if e.get() else 0) for k, e in self.stok_per_jenis_entries.items()}
        except ValueError:
            self.show_error_popup("Input tidak valid. Pastikan semua kolom terisi angka.")
            return
        
        self.last_prediction_result = self.fuzzy_predictor.predict(inputs)
        res = self.last_prediction_result
        self.distribusi_mamdani = calculate_distribution(res['mamdani_result'], stok_per_jenis, self.proporsi_dasar)
        self.distribusi_tsukamoto = calculate_distribution(res['tsukamoto_result'], stok_per_jenis, self.proporsi_dasar)
        
        method = self.metode_var.get()
        final_total = res['mamdani_result'] if method == "Mamdani" else res['tsukamoto_result']
        final_dist = self.distribusi_mamdani if method == "Mamdani" else self.distribusi_tsukamoto
        
        data_row = [
            datetime.combine(self.selected_date, datetime.now().time()).strftime('%d-%m-%Y %H:%M'), 
            f"{inputs['riwayatPenjualan']:.0f}", f"{inputs['stokSisa']:.0f}", f"{inputs['jumlahPelanggan']:.0f}", 
            "Hari Kerja" if day_of_week <= 4 else "Akhir Pekan", self.hari_khusus_var.get(), method, f"{final_total:.2f}"
        ]
        for k in self.jenis_roti_keys: data_row.append(f"{stok_per_jenis.get(k, 0):.0f}")
        for k in self.jenis_roti_keys: data_row.append(f"{final_dist.get(k, 0)}")
        
        self.prepared_data_to_save = tuple(data_row)
        self.update_visuals()
        self.update_distribusi_panel()
        self.tab_view.set("Pembagian Produksi")
        self.save_button.configure(state="normal", fg_color="#028A0F", text_color="white")
        self.reset_button.configure(state="normal", text="Reset", fg_color="#D3D3D3", text_color="black")
        
    def reset_ui(self):
        self._unlock_inputs()
        self.last_prediction_result = None
        self.prepared_data_to_save = None
        self.hasil_label.configure(text="Hasil Prediksi Total: ...")
        self.interpretasi_label.configure(text="")
        
        for key, entry in self.entries.items():
            if key != "stokSisa":
                entry.delete(0, 'end')
                self._on_entry_focus_out(None, entry, self.input_fields[key][1])
            else:
                self.ignore_manual_validation = True
                entry.configure(state="normal"); entry.delete(0, 'end'); entry.configure(state="readonly")
                self.ignore_manual_validation = False
        
        self.hari_khusus_var.set("Tidak")
        self._clear_stok_jenis_entries()
        self.distribusi_tree.delete(*self.distribusi_tree.get_children())
        self.update_visuals()
        self.save_button.configure(state="disabled", fg_color="gray")
        self.reset_button.configure(text="Reset", fg_color="#D3D3D3", text_color="black", state="disabled")

    def save_to_history(self):
        if not self.prepared_data_to_save: return
        self.prediction_history.append({'id': str(uuid.uuid4()), 'datetime': datetime.now(), 'data': self.prepared_data_to_save})
        self.save_history_to_json()
        self.update_year_filter_options(); self.apply_history_filter()
        self._lock_inputs()
        self.save_button.configure(state="disabled", fg_color="gray")
        self.reset_button.configure(text="Input Baru", fg_color="#028A0F", text_color="white")
        self.show_error_popup("Data berhasil disimpan ke riwayat!")

    def load_history_from_json(self):
        if os.path.exists(self.history_file):
            try:
                with open(self.history_file, 'r', encoding='utf-8') as f:
                    history_data = json.load(f)
                    self.prediction_history = []
                    for item in history_data:
                        data_list = list(item['data'])
                        if len(data_list) < 30: data_list.extend(["0"] * (30 - len(data_list)))
                        self.prediction_history.append({'id': item.get('id', str(uuid.uuid4())), 'datetime': datetime.fromisoformat(item['datetime']), 'data': tuple(data_list[:30])})
            except: self.prediction_history = []
        else: self.prediction_history = []

    def save_history_to_json(self):
        try:
            history_to_save = [{'id': i['id'], 'datetime': i['datetime'].isoformat(), 'data': i['data']} for i in self.prediction_history]
            with open(self.history_file, 'w', encoding='utf-8') as f: json.dump(history_to_save, f, indent=4, ensure_ascii=False)
        except: pass

    def setup_treeview_style(self):
        style = ttk.Style(self); style.theme_use("default")
        style.configure("Treeview", background="#FFFFFF", foreground="black", fieldbackground="#FFFFFF", rowheight=40, font=('Calibri', 14))
        style.configure("Treeview.Heading", background="#F0F0F0", font=('Calibri', 15, 'bold'))
        style.map('Treeview', background=[('selected', '#8B4513')], foreground=[('selected', 'white')])
        style.configure("Distribusi.Treeview", background="#FFFFFF", foreground="black", fieldbackground="#FFFFFF", rowheight=45, font=('Calibri', 16))
        style.configure("Distribusi.Treeview.Heading", background="#F0F0F0", font=('Calibri', 17, 'bold'))

    def _update_clock(self):
        hari = {"Monday": "Senin", "Tuesday": "Selasa", "Wednesday": "Rabu", "Thursday": "Kamis", "Friday": "Jumat", "Saturday": "Sabtu", "Sunday": "Minggu"}
        bulan = {1: "Jan", 2: "Feb", 3: "Mar", 4: "Apr", 5: "Mei", 6: "Jun", 7: "Jul", 8: "Ags", 9: "Sep", 10: "Okt", 11: "Nov", 12: "Des"}
        now = datetime.now()
        day_name = hari.get(now.strftime('%A'), ""); time_string = f"{day_name}, {now.day:02d} {bulan.get(now.month, '')} {now.year} | {now.strftime('%H:%M:%S')}"
        self.clock_label.configure(text=time_string); self.after(1000, self._update_clock)

    def _format_date_with_day(self, date_obj):
        hari = {0: "Senin", 1: "Selasa", 2: "Rabu", 3: "Kamis", 4: "Jumat", 5: "Sabtu", 6: "Minggu"}
        return f"{hari.get(date_obj.weekday(), '')}, {date_obj.strftime('%d %B %Y')}"
        
    def _on_entry_focus_in(self, event, entry, default_value):
        if entry.get() == default_value:
            entry.delete(0, "end"); entry.configure(text_color="#000000")

    def _on_entry_focus_out(self, event, entry, default_value):
        if not entry.get():
            entry.insert(0, default_value); entry.configure(text_color=self.placeholder_color)

    def confirm_reset(self):
        is_history_mode = self.reset_button.cget("text") == "Input Baru"
        popup = ctk.CTkToplevel(self); popup.title("Konfirmasi"); popup.transient(self); popup.grab_set()
        popup.geometry(f"400x160+{self.winfo_x()+600}+{self.winfo_y()+400}")
        popup.configure(fg_color="#FDF5E6")
        msg = "Kembali ke mode input untuk prediksi baru?" if is_history_mode else "Reset semua input data?"
        ctk.CTkLabel(popup, text=msg, font=ctk.CTkFont(size=16), text_color="#8B4513").pack(pady=25)
        btn_frame = ctk.CTkFrame(popup, fg_color="transparent"); btn_frame.pack(pady=(0, 20))
        confirm_color = "#028A0F" if is_history_mode else "#d9534f" 
        ctk.CTkButton(btn_frame, text="Batal", command=popup.destroy, fg_color="gray", width=100).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Ya", command=lambda: [self.reset_ui(), popup.destroy()], fg_color=confirm_color, width=100).pack(side="left", padx=10)

    def show_error_popup(self, message):
        popup = ctk.CTkToplevel(self); popup.title("Info"); popup.transient(self); popup.grab_set()
        popup.geometry(f"400x160+{self.winfo_x()+600}+{self.winfo_y()+400}")
        popup.configure(fg_color="#FDF5E6")
        ctk.CTkLabel(popup, text=message, wraplength=380, font=ctk.CTkFont(size=14)).pack(pady=25, padx=20)
        ctk.CTkButton(popup, text="OK", command=popup.destroy, width=100, fg_color="#8B4513").pack(pady=(0, 20))

    def create_output_widgets(self):
        output_frame = ctk.CTkFrame(self, fg_color="#FFFFFF", corner_radius=10)
        output_frame.grid(row=0, column=1, padx=(0, 20), pady=20, sticky="nsew")
        output_frame.grid_rowconfigure(0, weight=1); output_frame.grid_columnconfigure(0, weight=1)
        
        self.analysis_frame = ctk.CTkFrame(output_frame, fg_color="transparent")
        self.analysis_frame.grid(row=0, column=0, sticky="nsew")
        self.analysis_frame.grid_rowconfigure(1, weight=1); self.analysis_frame.grid_columnconfigure(0, weight=1)
        
        top_bar = ctk.CTkFrame(self.analysis_frame, fg_color="transparent")
        top_bar.grid(row=0, column=0, pady=(20, 10), sticky="ew", padx=20)
        header_content = ctk.CTkFrame(top_bar, fg_color="transparent"); header_content.pack(fill="x")
        label_container = ctk.CTkFrame(header_content, fg_color="transparent"); label_container.pack(side="left", fill="both", expand=True)
        
        self.hasil_label = ctk.CTkLabel(label_container, text="Hasil Prediksi Total: ...", font=ctk.CTkFont(size=36, weight="bold"), text_color="#8B4513", anchor="w")
        self.hasil_label.pack(anchor="w")
        self.interpretasi_label = ctk.CTkLabel(label_container, text="", font=ctk.CTkFont(size=20, weight="bold"), anchor="w"); self.interpretasi_label.pack(anchor="w", pady=(0, 5))
        ctk.CTkButton(header_content, text="ⓘ Informasi", command=self.toggle_info_view, width=110, height=35).pack(side="right", anchor="n")
        
        self.tab_view = ctk.CTkTabview(self.analysis_frame, border_color="#8B4513", border_width=2)
        self.tab_view.grid(row=1, column=0, sticky="nsew", padx=20, pady=(0, 20))
        self.tab_view.add("Pembagian Produksi"); self.tab_view.add("Visualisasi FIS"); self.tab_view.add("Detail Inferensi"); self.tab_view.add("Riwayat")
        
        self.info_frame = ctk.CTkFrame(output_frame, fg_color="transparent")
        self.populate_info_frame(self.info_frame)
        self.setup_treeview_style()
        self.create_distribusi_hasil_panel(self.tab_view.tab("Pembagian Produksi"))
        self.create_visualisasi_tab(self.tab_view.tab("Visualisasi FIS"))
        self.create_inferensi_tab(self.tab_view.tab("Detail Inferensi"))
        self.create_riwayat_tab(self.tab_view.tab("Riwayat"))

    def create_distribusi_input_panel_visual(self, parent):
        self.distribusi_input_frame = ctk.CTkFrame(parent, fg_color="#F8F8F8", border_width=1, border_color="gray85", corner_radius=10)
        self.distribusi_input_frame.grid_columnconfigure((1, 3, 5), weight=1)
        header_dist = ctk.CTkFrame(self.distribusi_input_frame, fg_color="transparent")
        header_dist.grid(row=0, column=0, columnspan=6, pady=(15, 10), sticky="ew", padx=15)
        ctk.CTkLabel(header_dist, text="Input Stok Sisa (per Jenis Roti)", font=ctk.CTkFont(size=18, weight="bold"), text_color="#6B4F4F").pack(side="left")
        self.clear_stok_jenis_button = ctk.CTkButton(header_dist, text="Bersihkan", command=self._clear_stok_jenis_entries, width=90, height=30, fg_color="#d9534f", hover_color="#c9302c"); self.clear_stok_jenis_button.pack(side="right")
        row, col = 1, 0
        for key in self.jenis_roti_keys:
            ctk.CTkLabel(self.distribusi_input_frame, text=key+":", font=ctk.CTkFont(size=15)).grid(row=row, column=col, padx=(20, 5), pady=8, sticky="e")
            entry = ctk.CTkEntry(self.distribusi_input_frame, height=35, width=100, font=ctk.CTkFont(size=14)); entry.grid(row=row, column=col+1, padx=(0, 20), pady=8, sticky="ew")
            entry.bind("<FocusIn>", lambda e, ent=entry: self._on_entry_focus_in(e, ent, "0")); entry.bind("<FocusOut>", lambda e, ent=entry: self._on_entry_focus_out(e, ent, "0")); entry.bind("<KeyRelease>", self._on_stok_jenis_edit); self._on_entry_focus_out(None, entry, "0")
            self.stok_per_jenis_entries[key] = entry
            col += 2
            if col >= 6: col, row = 0, row + 1

    def create_distribusi_hasil_panel(self, tab):
        tab.grid_columnconfigure(0, weight=1); tab.grid_rowconfigure(1, weight=1)
        self.create_distribusi_input_panel_visual(tab); self.distribusi_input_frame.grid(row=0, column=0, sticky="ew", padx=15, pady=15)
        tree_frame = ctk.CTkFrame(tab, fg_color="transparent"); tree_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=(0, 15)); tree_frame.grid_columnconfigure(0, weight=1); tree_frame.grid_rowconfigure(0, weight=1)
        self.distribusi_tree = ttk.Treeview(tree_frame, columns=('jenis_roti', 'jumlah_produksi'), show='headings', style="Distribusi.Treeview", height=10)
        self.distribusi_tree.heading('jenis_roti', text='Jenis Roti'); self.distribusi_tree.heading('jumlah_produksi', text='Jumlah Produksi (pcs)'); self.distribusi_tree.column('jenis_roti', anchor='w', width=350); self.distribusi_tree.column('jumlah_produksi', anchor='center', width=200)
        scrollbar = ttk.Scrollbar(tree_frame, orient="vertical", command=self.distribusi_tree.yview); self.distribusi_tree.configure(yscrollcommand=scrollbar.set); self.distribusi_tree.grid(row=0, column=0, sticky="nsew"); scrollbar.grid(row=0, column=1, sticky="ns"); self.distribusi_tree.tag_configure('total', font=('Calibri', 18, 'bold'), background='#F0F0F0')

    def update_distribusi_panel(self, distribution_data=None, total_production=None):
        for item in self.distribusi_tree.get_children(): self.distribusi_tree.delete(item)
        dist = distribution_data if distribution_data else (self.distribusi_mamdani if self.metode_var.get() == "Mamdani" else self.distribusi_tsukamoto)
        total = total_production if total_production else (self.last_prediction_result.get(f'{self.metode_var.get().lower()}_result', 0) if self.last_prediction_result else 0)
        if not dist: return
        for jenis, jumlah in dist.items(): self.distribusi_tree.insert('', 'end', values=(jenis, f"{float(jumlah):.0f}"))
        self.distribusi_tree.insert('', 'end', values=("TOTAL PRODUKSI", f"{float(total):.0f}"), tags=('total',))

    def load_and_reanalyze_history(self, item_id):
        item = next((i for i in self.prediction_history if i['id'] == item_id), None)
        if not item: return
        data = item['data']; self._unlock_inputs(); self.entries['riwayatPenjualan'].delete(0, 'end'); self.entries['riwayatPenjualan'].insert(0, data[1]); self.entries['jumlahPelanggan'].delete(0, 'end'); self.entries['jumlahPelanggan'].insert(0, data[3]); self.hari_khusus_var.set(data[5]); self.metode_var.set(data[6])
        try:
            dt_obj = datetime.strptime(data[0].split()[0], '%d-%m-%Y').date(); self.selected_date = dt_obj; self.date_entry.configure(state="normal"); self.date_entry.delete(0, "end"); self.date_entry.insert(0, self._format_date_with_day(self.selected_date)); self.date_entry.configure(state="readonly")
        except: pass
        for i, key in enumerate(self.jenis_roti_keys):
            entry = self.stok_per_jenis_entries.get(key); (entry.delete(0, 'end'), entry.insert(0, data[8+i])) if entry else None
        self._on_stok_jenis_edit()
        try:
            inputs_recalc = {'riwayatPenjualan': float(data[1]), 'stokSisa': float(data[2]), 'jumlahPelanggan': float(data[3]), 'jenisHari': 3.0 if data[4] == "Hari Kerja" else 6.5, 'hariKhusus': 1.0 if data[5] == "Ya" else 0.0}
            self.last_prediction_result = self.fuzzy_predictor.predict(inputs_recalc)
        except: pass
        self.update_visuals(); self.hasil_label.configure(text=f"Hasil Riwayat ({data[6]}): {float(data[7]):.2f}"); self.update_distribusi_panel(distribution_data={k: data[19+i] for i, k in enumerate(self.jenis_roti_keys)}, total_production=data[7]); self._lock_inputs(); self.reset_button.configure(text="Input Baru", state="normal", fg_color="#028A0F", text_color="white"); self.tab_view.set("Pembagian Produksi")

    def update_visuals(self):
        if not self.last_prediction_result: return
        method = self.metode_var.get(); res = self.last_prediction_result; val = res.get(f'{method.lower()}_result', 0)
        if "Riwayat" not in self.hasil_label.cget("text"):
            self.hasil_label.configure(text=f"Hasil Prediksi Total ({method}): {val:.2f}"); text, col = ("Rekomendasi: Rendah", "#d9534f") if val < 680 else (("Rekomendasi: Sedang", "#5cb85c") if val < 870 else ("Rekomendasi: Tinggi", "#428bca"))
            self.interpretasi_label.configure(text=text, text_color=col)
        self.update_inference_details_tab(); [self.plot_single_input(key, res['inputs'][key], res['mu_vals'][key]) for key in self.fuzzy_predictor.config['inputs']]
        self.plot_output_mamdani(res['mamdani_result'], res['mamdani_agg_data']) if method == "Mamdani" else self.show_tsukamoto_message_on_plot()

    def toggle_info_view(self):
        (self.analysis_frame.grid_forget(), self.info_frame.grid(row=0, column=0, sticky="nsew")) if self.analysis_frame.winfo_viewable() else (self.info_frame.grid_forget(), self.analysis_frame.grid(row=0, column=0, sticky="nsew"))

    def confirm_exit(self):
        """Membuat pop-up konfirmasi keluar yang selalu di depan (Modal Topmost)."""
        popup = ctk.CTkToplevel(self)
        popup.title("Konfirmasi Keluar")
        
        popup.transient(self)      
        popup.grab_set()           
        popup.attributes("-topmost", True) 
        
        popup_width, popup_height = 400, 160
        x = self.winfo_x() + (self.winfo_width() // 2) - (popup_width // 2)
        y = self.winfo_y() + (self.winfo_height() // 2) - (popup_height // 2)
        popup.geometry(f"{popup_width}x{popup_height}+{x}+{y}")
        popup.configure(fg_color="#FDF5E6")
        
        ctk.CTkLabel(popup, text="Apakah Anda yakin ingin keluar?", 
                     font=ctk.CTkFont(size=16), text_color="#8B4513").pack(pady=25)
        
        btn_f = ctk.CTkFrame(popup, fg_color="transparent")
        btn_f.pack(fill="x", padx=20)
        
        ctk.CTkButton(btn_f, text="Tidak", command=popup.destroy, 
                      fg_color="#D3D3D3", text_color="black", width=120).pack(side="left", expand=True, padx=10)
        ctk.CTkButton(btn_f, text="Ya", command=self.destroy, 
                      fg_color="#d9534f", text_color="white", width=120).pack(side="left", expand=True, padx=10)

    def _update_reset_filter_button_state(self):
        self.reset_filter_button.configure(state="normal" if not (all(v.get() == "Semua" for v in [self.filter_bulan_var, self.filter_tahun_var, self.filter_metode_var, self.filter_jenis_hari_var, self.filter_khusus_var]) and self.filter_sort_var.get() == "Terbaru") else "disabled")