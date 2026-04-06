import customtkinter as ctk
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import numpy as np

def create_visualisasi_tab(self, tab):
    vis_main_frame = ctk.CTkFrame(tab, fg_color="transparent")
    vis_main_frame.pack(fill="both", expand=True)
    self.view_switcher = ctk.CTkSegmentedButton(vis_main_frame,
                                                values=["Input", "Output"],
                                                command=self.switch_view,
                                                font=ctk.CTkFont(
                                                    size=14, weight="bold"),
                                                text_color="white",
                                                selected_color="#6B4F4F",
                                                selected_hover_color="#8B4A53",
                                                unselected_color="gray50",
                                                unselected_hover_color="gray30",
                                                border_width=1,
                                                fg_color="#F0F0F0")
    self.view_switcher.pack(pady=10)

    self.output_plot_frame = ctk.CTkFrame(
        vis_main_frame, fg_color="transparent")
    self.input_plots_frame = ctk.CTkFrame(
        vis_main_frame, fg_color="transparent")

    # --- PENYESUAIAN RASIO DAN UKURAN GRAFIK OUTPUT ---
    self.fig_out = plt.Figure(figsize=(10, 7), dpi=100, facecolor="#FFFFFF", layout="constrained")
    
    self.ax_out = self.fig_out.add_subplot(111)
    self.canvas_out = FigureCanvasTkAgg(
        self.fig_out, master=self.output_plot_frame)
    # REVISI: Gunakan grid agar bisa expand
    self.canvas_out.get_tk_widget().grid(row=0, column=0, sticky="nsew", padx=20, pady=10)
    self.output_plot_frame.grid_rowconfigure(0, weight=1)
    self.output_plot_frame.grid_columnconfigure(0, weight=1)


    # --- REVISI LAYOUT GRID UNTUK 5 INPUT ---
    self.input_plots_frame.grid_columnconfigure((0, 1), weight=1)
    # Tambahkan row 2 untuk item ke-5
    self.input_plots_frame.grid_rowconfigure((0, 1, 2), weight=1) 
    
    self.figs_in, self.axes_in, self.canvases_in = {}, {}, {}
    
    input_keys = list(self.fuzzy_predictor.config['inputs'].keys())

    for i, key in enumerate(input_keys):
        row, col, cspan = 0, 0, 1
        # Perbesar ukuran grafik standar
        fsize = (4.5, 3.5) 

        if i < 4:
            # Layout 2x2 untuk 4 item pertama
            row, col = i // 2, i % 2
        else:
            # Layout 1x1 (span 2 kolom) untuk item ke-5
            row, col = 2, 0
            cspan = 2
            # Buat lebih lebar karena span
            fsize = (9, 3.5) 

        self.figs_in[key] = plt.Figure(figsize=fsize, dpi=100, facecolor="#FFFFFF", layout="constrained")
        self.axes_in[key] = self.figs_in[key].add_subplot(111)
        self.canvases_in[key] = FigureCanvasTkAgg(
            self.figs_in[key], master=self.input_plots_frame)
        
        # Gunakan parameter grid dinamis
        self.canvases_in[key].get_tk_widget().grid(
            row=row, column=col, columnspan=cspan, sticky="nsew", padx=5, pady=5)

def switch_view(self, view):
    self.output_plot_frame.pack_forget()
    self.input_plots_frame.pack_forget()
    if view == "Input":
        self.input_plots_frame.pack(fill="both", expand=True)
    else:
        self.output_plot_frame.pack(fill="both", expand=True)


def plot_single_input(self, key, input_val, mu_vals):
    ax = self.axes_in[key]
    ax.clear()
    input_def = self.fuzzy_predictor.config['inputs'][key]
    x_range = np.linspace(
        input_def['range'][0], input_def['range'][1], 500)
    color_map = {'Sedikit': '#d9534f', 'Sedang': '#5cb85c',
                 'Banyak': '#428bca', 'Hari Kerja': '#5bc0de', 'Akhir Pekan': '#f0ad4e',
                 'Tidak': 'gray', 'Ya': '#d9534f'} # Warna untuk Hari Khusus

    for i, (name, params) in enumerate(input_def['mfs'].items()):
        y_range = np.array(
            [self.fuzzy_predictor._trapmf(x, params) for x in x_range])
        color = color_map.get(name, '#777777')
        ax.plot(x_range, y_range, label=name, color=color, linewidth=2) 
        if mu_vals[i] > 0:
            ax.fill_between(x_range, 0, y_range,
                            where=y_range > 0, color=color, alpha=0.2)

    active_mus = sorted([val for val in mu_vals if val > 0], reverse=True)

    for mu in active_mus:
        # Cari index asli untuk label, untuk jaga-jaga jika ada nilai mu yg sama
        original_indices = [idx for idx, val in enumerate(mu_vals) if val == mu]
        i = original_indices[0] 

        ax.plot([input_val, input_val], [0, mu], 'r--', linewidth=1.5)
        ax.plot([input_def['range'][0], input_val],
                [mu, mu], 'r--', linewidth=1.5)

        horizontal_alignment = 'left'
        x_offset = (x_range[-1] - x_range[0]) * 0.025
        x_pos = input_val + x_offset if input_val + x_offset < x_range[-1] else input_val - x_offset
        
        if (input_val - x_range[0]) / (x_range[-1] - x_range[0]) > 0.65:
            horizontal_alignment = 'right'
            x_pos = input_val - x_offset

        vertical_alignment = 'center'
        if len(active_mus) > 1:
            if mu == active_mus[0]:
                vertical_alignment = 'bottom'
            elif mu == active_mus[-1]:
                vertical_alignment = 'top'

        ax.text(x_pos, mu, f"μ={mu:.2f}",
                color='red',
                va=vertical_alignment,
                ha=horizontal_alignment,
                fontsize=10, 
                fontweight='bold',
                bbox=dict(facecolor='white', alpha=0.8, edgecolor='none', pad=0.2))

    ax.axvline(x=input_val, color='black', linestyle='-')
    ax.set_title(input_def['name'], fontsize=14) 
    ax.set_ylim(-0.05, 1.1)
    ax.legend(fontsize=10) 
    ax.grid(True, linestyle='--', alpha=0.5)
    self.canvases_in[key].draw()

def plot_output_mamdani(self, result_line, aggregated_data):
    self.ax_out.clear()
    output_def = self.fuzzy_predictor.config['output']['jumlahProduksi']
    x_range = np.arange(output_def['range']
                        [0], output_def['range'][1] + 1, 1)
    colors = {'Sedikit': '#d9534f',
              'Sedang': '#5cb85c', 'Banyak': '#428bca'}

    for name, params in output_def['mfs'].items():
        y_range = [self.fuzzy_predictor._trapmf(
            x, params) for x in x_range]
        self.ax_out.plot(x_range, y_range, label=name,
                         color=colors[name], linewidth=2.5) 

    if aggregated_data:
        implications = aggregated_data.get('implications', {})
        for name, imp_y in implications.items():
            if np.any(imp_y > 0):
                self.ax_out.fill_between(
                    x_range, imp_y, color=colors[name], alpha=0.4, label=f'Area {name}')

        overlap_areas = []
        if 'Sedikit' in implications and 'Sedang' in implications:
             overlap_areas.append(np.minimum(implications['Sedikit'], implications['Sedang']))
        if 'Sedang' in implications and 'Banyak' in implications:
             overlap_areas.append(np.minimum(implications['Sedang'], implications['Banyak']))
        
        if overlap_areas:
            total_overlap = np.zeros_like(x_range)
            for area in overlap_areas:
                total_overlap = np.maximum(total_overlap, area)
            
            if np.any(total_overlap > 0):
                self.ax_out.fill_between(
                    x_range, total_overlap, color='none', edgecolor='black', hatch='//', label='Irisan')

    if result_line is not None:
        self.ax_out.axvline(x=result_line, color='saddlebrown', linestyle='--',
                            linewidth=2.5, label=f'Hasil Centroid: {result_line:.2f}')

    self.ax_out.set_title(
        "Fungsi Keanggotaan Output (Mamdani)", fontsize=16) 
    self.ax_out.set_xlabel("Jumlah Produksi Roti", fontsize=12)
    self.ax_out.set_ylabel("Derajat Keanggotaan", fontsize=12)

    handles, labels = self.ax_out.get_legend_handles_labels()
    by_label = dict(zip(labels, handles))
    self.ax_out.legend(by_label.values(), by_label.keys())

    self.ax_out.grid(True, linestyle='--', alpha=0.6, which='both')

    self.canvas_out.draw()

def show_tsukamoto_message_on_plot(self):
    self.ax_out.clear()
    self.ax_out.text(0.5, 0.5, 'Metode Tsukamoto tidak menghasilkan\ngrafik agregasi karena langsung menghitung\nnilai tegas (crisp) dari setiap aturan.',
                     ha='center', va='center', fontsize=15, wrap=True,
                     bbox=dict(boxstyle="round,pad=0.8", fc="#F0F0F0", ec="none"))
    self.ax_out.set_xticks([])
    self.ax_out.set_yticks([])
    for spine in self.ax_out.spines.values():
        spine.set_visible(False)
        
    self.canvas_out.draw()