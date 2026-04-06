import customtkinter as ctk
import calendar
from datetime import date

# --- KELAS UNTUK KALENDER POPUP ---
class CalendarApp:
    def __init__(self, master, initial_date=None):
        self.master = master
        self.selected_date = initial_date

        if initial_date:
            self._year = initial_date.year
            self._month = initial_date.month
        else:
            today = date.today()
            self._year = today.year
            self._month = today.month

        self.master.grid_columnconfigure(0, weight=1)
        self.master.grid_rowconfigure(1, weight=1)

        self.header_frame = ctk.CTkFrame(self.master, fg_color="transparent")
        self.header_frame.grid(row=0, column=0, pady=10, padx=10, sticky="ew")

        self.prev_button = ctk.CTkButton(
            self.header_frame, text="<", command=self.prev_month, width=40)
        self.prev_button.pack(side="left", padx=5)

        self.month_year_label = ctk.CTkLabel(
            self.header_frame, text="", font=ctk.CTkFont(size=16, weight="bold"))
        self.month_year_label.pack(side="left", expand=True)

        self.next_button = ctk.CTkButton(
            self.header_frame, text=">", command=self.next_month, width=40)
        self.next_button.pack(side="right", padx=5)

        self.cal_frame = ctk.CTkFrame(self.master)
        self.cal_frame.grid(row=1, column=0, padx=10, pady=(0, 10))

        self.create_calendar()

    def create_calendar(self):
        # Hapus widget lama
        for widget in self.cal_frame.winfo_children():
            widget.destroy()

        # Update label bulan dan tahun
        cal = calendar.Calendar()
        month_name = calendar.month_name[self._month]
        self.month_year_label.configure(text=f"{month_name} {self._year}")

        # Buat header hari (Sen, Sel, ...)
        days = ["Sen", "Sel", "Rab", "Kam", "Jum", "Sab", "Min"]
        for i, day in enumerate(days):
            label = ctk.CTkLabel(self.cal_frame, text=day,
                                 font=ctk.CTkFont(size=12, weight="bold"))
            label.grid(row=0, column=i, padx=5, pady=5)

        # Buat tombol tanggal
        month_days = cal.monthdatescalendar(self._year, self._month)
        for r, week in enumerate(month_days):
            for c, day_date in enumerate(week):
                state = "normal" if day_date.month == self._month else "disabled"

                fg_color = "#8B4513" if day_date == date.today() else "gray70"
                text_color = "white" if day_date == date.today() else "black"

                if day_date == self.selected_date:
                    fg_color = "#6B4F4F"
                    text_color = "white"

                btn = ctk.CTkButton(
                    self.cal_frame,
                    text=str(day_date.day),
                    width=40, height=40,
                    command=lambda d=day_date: self.select_date(d),
                    state=state,
                    fg_color=fg_color,
                    text_color=text_color
                )
                btn.grid(row=r + 1, column=c, padx=2, pady=2)

    def prev_month(self):
        if self._month == 1:
            self._month = 12
            self._year -= 1
        else:
            self._month -= 1
        self.create_calendar()

    def next_month(self):
        if self._month == 12:
            self._month = 1
            self._year += 1
        else:
            self._month += 1
        self.create_calendar()

    def select_date(self, d):
        self.selected_date = d
        self.master.destroy()
