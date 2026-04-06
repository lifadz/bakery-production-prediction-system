import customtkinter as ctk
from tkinter import ttk
import textwrap
import numpy as np


def _wrap_text(text, width=85):
    """Wraps text for display in the treeview."""
    return '\n'.join(textwrap.wrap(text, width=width, break_long_words=False, replace_whitespace=False))


def create_inferensi_tab(self, tab):
    frame = ctk.CTkFrame(tab, fg_color="transparent")
    frame.pack(fill="both", expand=True)
    frame.grid_columnconfigure(0, weight=1)
    frame.grid_rowconfigure(2, weight=1)

    # Mengubah rowheight pada style Treeview khusus untuk tab ini
    style = ttk.Style(self)
    style.configure("Inferensi.Treeview",
                    rowheight=65, font=('Calibri', 16))

    self.aturan_tree = ttk.Treeview(frame, columns=(
        'no', 'alpha', 'aturan'), show='headings', style="Inferensi.Treeview", height=5)
    self.aturan_tree.heading('no', text='No.')
    self.aturan_tree.heading('alpha', text='Nilai Alpha (α)')
    self.aturan_tree.heading('aturan', text='Isi Aturan')
    self.aturan_tree.column('no', width=80, anchor='center', stretch=False)
    self.aturan_tree.column(
        'alpha', width=150, anchor='center', stretch=False)
    self.aturan_tree.column('aturan', stretch=True)
    self.aturan_tree.grid(row=0, column=0, sticky="ew", padx=5, pady=5)

    ctk.CTkLabel(frame, text="Detail Proses Fuzzy", font=ctk.CTkFont(
        size=18, weight="bold")).grid(row=1, column=0, pady=(10, 5), sticky="w", padx=5)
    self.inference_details_text = ctk.CTkTextbox(
        frame, wrap="word", font=("Calibri", 15), border_spacing=10)
    self.inference_details_text.grid(
        row=2, column=0, sticky="nsew", padx=5, pady=(0, 5))
    self.inference_details_text.configure(state="disabled")


def update_inference_details_tab(self):
    if not self.last_prediction_result:
        return

    res = self.last_prediction_result
    method = self.metode_var.get()

    for item in self.aturan_tree.get_children():
        self.aturan_tree.delete(item)

    active_rules = res.get('active_rules', [])
    for r in active_rules:
        rule_def = self.fuzzy_predictor.config['rules'][r['rule_index']]
        labels = self.fuzzy_predictor.config['rule_labels']

        # REVISI: Penambahan 'Hari Khusus' (hk) pada teks aturan
        rule_text = f"IF Riwayat is {labels['rp'][rule_def[0]-1]} AND Stok is {labels['ss'][rule_def[1]-1]} AND Pelanggan is {labels['p'][rule_def[2]-1]} AND Hari is {labels['h'][rule_def[3]-1]} AND Hari Khusus is {labels['hk'][rule_def[4]-1]} THEN Produksi is {labels['out'][rule_def[5]-1]}"

        wrapped_text = _wrap_text(rule_text)
        self.aturan_tree.insert('', 'end', values=(
            r['rule_index']+1, f"{r['alpha']:.4f}", wrapped_text))

    explanation = ""
    if not active_rules:
        explanation = "Tidak ada aturan yang aktif untuk kombinasi input ini."
    else:
        fuzz_details = []
        for key, val in res['inputs'].items():
            input_config = self.fuzzy_predictor.config['inputs'][key]
            mu_values = res['mu_vals'][key]
            mf_names = list(input_config['mfs'].keys())

            active_mu_str = ", ".join(
                [f"μ_{mf_names[i]}={mu_values[i]:.2f}" for i, mu in enumerate(mu_values) if mu > 0])
            fuzz_details.append(
                f"    - {input_config['name']} ({val}): {active_mu_str}")

        fuzz_section = (
            f"1. Fuzzifikasi (Menentukan Derajat Keanggotaan Input)\n" +
            "\n".join(fuzz_details)
        )

        if method == "Mamdani":
            mamdani_num = res.get('mamdani_num', 0)
            mamdani_den = res.get('mamdani_den', 1)
            mamdani_result = res.get('mamdani_result', 0)
            
            # Deteksi himpunan output mana saja yang aktif dan berapa max alpha-nya
            implications = res['mamdani_agg_data'].get('implications', {})
            active_outputs_desc = []
            for label, values in implications.items():
                max_alpha = np.max(values)
                if max_alpha > 0:
                    active_outputs_desc.append(f"Output '{label}' dipotong pada ketinggian α={max_alpha:.2f}")

            active_outputs_str = "\n    - ".join(active_outputs_desc)
            num_rules = len(active_rules)
            
            explanation = (
                f"PROSES FUZZY INFERENCE SYSTEM (MAMDANI)\n\n"
                f"{fuzz_section}\n\n"
                f"2. Evaluasi Aturan & Implikasi (Inference)\n"
                f"    - Sistem menemukan {num_rules} aturan yang aktif (α > 0).\n"
                f"    - Fungsi Implikasi (MIN): Setiap aturan membatasi daerah himpunan outputnya setinggi nilai α.\n"
                f"    - Rincian Pemotongan:\n    - {active_outputs_str}\n\n"
                f"3. Agregasi Aturan (Aggregation)\n"
                f"    - Fungsi Agregasi (MAX): Seluruh daerah output yang telah dipotong digabungkan menjadi satu daerah solusi berwarna merah (lihat grafik Visualisasi).\n\n"
                f"4. Defuzzifikasi (Penegasan)\n"
                f"    - Metode: Center of Area (Centroid) — Mencari titik tengah dari daerah solusi.\n"
                f"    - Rumus: Σ(x * μ(x)) / Σ(μ(x))\n"
                f"    - Total Momen (Numerator): {mamdani_num:,.2f}\n"
                f"    - Total Luas Area (Denominator): {mamdani_den:,.2f}\n"
                f"    - Hasil Prediksi Akhir: {mamdani_num:,.2f} / {mamdani_den:,.2f} = {mamdani_result:.2f}"
            )
        elif method == "Tsukamoto":
            tsukamoto_details = res.get('tsukamoto_z_details', [])
            z_calcs_str = []
            
            for item in tsukamoto_details:
                rule_idx = item['rule']['rule_index']
                alpha = item['rule']['alpha']
                z = item['z']
                # Ambil label output untuk aturan ini
                out_idx = item['rule']['consequent_idx'] - 1 
                out_label = self.fuzzy_predictor.config['rule_labels']['out'][out_idx]
                
                if out_label == 'Sedikit':
                    # Monoton Turun: 720 (Batas Atas Himpunan) ke 500 (Batas Bawah Himpunan) -> Rentang 220
                    formula_desc = f"720 - (α * 220)" 
                    calc_desc = f"720 - ({alpha:.2f} * 220)"
                elif out_label == 'Sedang':
                    # Monoton Naik: 680 (Batas Bawah Himpunan) ke 900 (Batas Atas Himpunan) -> Rentang 220
                    formula_desc = f"680 + (α * 220)"
                    calc_desc = f"680 + ({alpha:.2f} * 220)"
                elif out_label == 'Banyak':
                    # Monoton Naik: 870 (Batas Bawah Himpunan) ke 1100 (Batas Atas Himpunan) -> Rentang 230
                    formula_desc = f"870 + (α * 230)"
                    calc_desc = f"870 + ({alpha:.2f} * 230)"
                else:
                    formula_desc = "?"
                    calc_desc = "?"
                
                z_calcs_str.append(
                    f"    - Aturan {rule_idx+1} (Output: {out_label}):\n"
                    f"      Rumus: z = {formula_desc}\n"
                    f"      (Angka pengali adalah panjang rentang himpunan {out_label})\n"
                    f"      Hitungan: z = {calc_desc} = {z:.2f}"
                )

            den_val = sum(r['alpha'] for r in active_rules)
            if den_val == 0: den_val = 1 

            num_val = res.get('tsukamoto_result', 0) * den_val
            tsukamoto_result = res.get('tsukamoto_result', 0)
            
            num_str_short = f"{num_val:,.2f}"
            den_str_short = f"{den_val:.3f}"
            
            num_rules = len(active_rules)
            explanation = (
                f"PROSES FUZZY INFERENCE SYSTEM (TSUKAMOTO)\n\n"
                f"{fuzz_section}\n\n"
                f"2. Inferensi & Implikasi Monoton\n"
                f"    - Ditemukan {num_rules} aturan aktif berdasarkan input.\n"
                f"    - Berbeda dengan Mamdani, Tsukamoto tidak menggunakan pemotongan area. Output setiap aturan direpresentasikan dengan himpunan fuzzy monoton (garis lurus naik/turun).\n"
                f"    - Nilai predikat α langsung dipetakan ke nilai tegas (z) melalui invers fungsi keanggotaan output. Angka konstan (seperti 720, 680) berasal dari batas himpunan fuzzy yang didefinisikan:\n\n" +
                "\n".join(z_calcs_str) + "\n\n"
                f"3. Defuzzifikasi (Rata-rata Terbobot)\n"
                f"    - Nilai akhir adalah rata-rata dari semua nilai z, dengan pembobot nilai α.\n"
                f"    - Rumus: Σ(α * z) / Σ(α)\n"
                f"    - Total (Bobot x Nilai) / Total Bobot: {num_str_short} / {den_str_short}\n"
                f"    - Hasil Prediksi Akhir: {num_str_short} / {den_str_short} = {tsukamoto_result:.2f}"
            )
            
    self.inference_details_text.configure(state="normal")
    self.inference_details_text.delete("1.0", "end")
    self.inference_details_text.insert("1.0", explanation)
    self.inference_details_text.configure(state="disabled")