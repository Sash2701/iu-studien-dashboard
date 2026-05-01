import customtkinter as ctk
from steuerung import DashboardSteuerung

# FARBSCHEMA definieren
CTK_GELB = "#FFC107"
CTK_HELLBLAU = "#E1F5FE"
CTK_HEADER_TXT = "#01579B"

class DashboardView(ctk.CTk):
    def __init__(self, steuerung):
        super().__init__()
        self.steuerung = steuerung

        # Fenster-Konfiguration
        self.title("IU Studium Dashboard - " + self.steuerung.studium.titel)
        self.geometry("1100x800") # Etwas breiter gemacht für die Kacheln
        ctk.set_appearance_mode("System")

        # Hintergrundfarbe des gesamten Fensters
        self.configure(fg_color=CTK_HELLBLAU)

        # Gitter-Konfiguration (Grid)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(3, weight=1) # Die Tabelle soll sich ausdehnen

        # 1. HEADER (Studenten-Info als gelbes Banner)
        self.header_frame = ctk.CTkFrame(self, fg_color=CTK_GELB, corner_radius=0)
        self.header_frame.grid(row=0, column=0, padx=0, pady=(0, 10), sticky="ew")

        self.lbl_name = ctk.CTkLabel(self.header_frame, text="Student: Sasha Furtwängler", font=("Arial", 14, "bold"), text_color=CTK_HEADER_TXT)
        self.lbl_name.pack(side="left", padx=20, pady=15)

        self.lbl_id = ctk.CTkLabel(self.header_frame, text="Matrikel: IU14153576", font=("Arial", 14, "bold"), text_color=CTK_HEADER_TXT)
        self.lbl_id.pack(side="left", padx=20)

        # Aktuelles Semester im Header anzeigen
        sem = self.steuerung.berechne_aktuelles_semester()
        self.lbl_sem = ctk.CTkLabel(self.header_frame, text=f"Aktuelles Semester: {sem}", font=("Arial", 14, "bold"), text_color=CTK_HEADER_TXT)
        self.lbl_sem.pack(side="right", padx=20)

        # 2. KPI KACHELN (Nebeneinander)
        self.kpi_container = ctk.CTkFrame(self, fg_color="transparent")
        self.kpi_container.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        for i in range(4): self.kpi_container.grid_columnconfigure(i, weight=1)

        self.card_schnitt = self.create_kpi_card(self.kpi_container, 0, "Notenschnitt")
        self.card_ziel = self.create_kpi_card(self.kpi_container, 1, "Zielschnitt", str(self.steuerung.studium.ziel_schnitt))
        self.card_delta = self.create_kpi_card(self.kpi_container, 2, "Delta")
        self.card_fortschritt = self.create_kpi_card(self.kpi_container, 3, "Fortschritt %")

        # 3. PROGRESS BAR
        self.progress_bar = ctk.CTkProgressBar(self, height=20)
        self.progress_bar.grid(row=2, column=0, padx=20, pady=20, sticky="ew")
        self.progress_bar.set(0) # Startwert

        # 4. MODUL TABELLE (Scrollbar mit Gitter für Semester)
        self.scroll_frame = ctk.CTkScrollableFrame(self, fg_color="transparent")
        self.scroll_frame.grid(row=3, column=0, padx=20, pady=10, sticky="nsew")

        # Wir definieren 2 Spalten für die Semester-Kacheln
        self.scroll_frame.grid_columnconfigure(0, weight=1)
        self.scroll_frame.grid_columnconfigure(1, weight=1)

        # Button zum Aktualisieren
        self.btn_refresh = ctk.CTkButton(self, text="Daten berechnen & Ansicht aktualisieren", command=self.update_view)
        self.btn_refresh.grid(row=4, column=0, padx=20, pady=20)

    def create_kpi_card(self, master, col, title, value="--"):
        frame = ctk.CTkFrame(master, fg_color="white", corner_radius=10)
        frame.grid(row=0, column=col, padx=10, sticky="nsew")
        lbl_title = ctk.CTkLabel(frame, text=title, font=("Arial", 12), text_color="black")
        lbl_title.pack(pady=(10, 0))
        lbl_val = ctk.CTkLabel(frame, text=value, font=("Arial", 24, "bold"), text_color="black")
        lbl_val.pack(pady=(0, 10))
        return lbl_val

    def update_view(self):
        # Daten berechnen
        schnitt = self.steuerung.berechne_schnitt()
        delta = self.steuerung.berechne_delta()
        prozent = self.steuerung.berechne_fortschritt()

        # Labels aktualisieren
        self.card_schnitt.configure(text=f"{schnitt:.2f}")
        self.card_delta.configure(text=f"{delta:+.2f}")
        self.card_fortschritt.configure(text=f"{prozent}%")

        # Progressbar füllen
        self.progress_bar.set(prozent / 100)

        # Tabelle leeren
        for widget in self.scroll_frame.winfo_children():
            widget.destroy()

        # 1. Module nach Semester sortieren
        module_nach_semester = {}
        for m in self.steuerung.studium.module:
            sem = m.semester
            if sem not in module_nach_semester:
                module_nach_semester[sem] = []
            module_nach_semester[sem].append(m)

        # 2. Semester aufsteigend durchgehen
        sortierte_semester = sorted(module_nach_semester.keys())

        for index, sem in enumerate(sortierte_semester):
            # Bestimme Reihe und Spalte (2 Kacheln nebeneinander)
            row = index // 2
            col = index % 2

            # Weißer Rahmen für jedes Semester
            sem_frame = ctk.CTkFrame(self.scroll_frame, fg_color="white", corner_radius=10)
            sem_frame.grid(row=row, column=col, padx=10, pady=10, sticky="nsew")

            # Titel des Semesters
            lbl_sem_titel = ctk.CTkLabel(sem_frame, text=f"Semester {sem}", font=("Arial", 16, "bold"), text_color=CTK_HEADER_TXT)
            lbl_sem_titel.pack(anchor="w", padx=15, pady=(10, 5))

            # Alle Module dieses Semesters auflisten
            for m in module_nach_semester[sem]:
                note_str = str(m.note) if hasattr(m, 'note') and m.note is not None else "-"

                # Farbzuweisung nach Status
                color = "gray"
                if m.status == "abgeschlossen": color = "green"
                elif m.status == "aktiv": color = "blue"

                # Modultext mit Zeilenumbruch (wraplength verhindert das Abschneiden)
                modul_text = f"• {m.titel}\n   Status: {m.status} | Note: {note_str}"
                lbl_modul = ctk.CTkLabel(sem_frame, text=modul_text, font=("Arial", 12), text_color=color, justify="left", wraplength=400)
                lbl_modul.pack(anchor="w", padx=15, pady=5)

if __name__ == "__main__":
    app = DashboardView(DashboardSteuerung())
    app.mainloop()
