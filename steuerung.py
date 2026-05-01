from modelle import Daten_verwalten, BenotetesModul

class DashboardSteuerung:
    def __init__(self):
        self.verwalter = Daten_verwalten()
        self.studium = self.verwalter.lade_daten()

    def berechne_schnitt(self):
        b = [m for m in self.studium.module if isinstance(m, BenotetesModul) and m.status == "abgeschlossen" and m.note is not None]
        return round(sum(m.note for m in b) / len(b), 2) if b else 0.0

    def berechne_delta(self):
        s = self.berechne_schnitt()
        return round(s - self.studium.ziel_schnitt, 2) if s > 0 else 0.0

    def berechne_fortschritt(self):
        e = [m for m in self.studium.module if m.status in ["abgeschlossen", "anerkannt"]]
        return round((len(e) / 35) * 100, 1)

    def berechne_aktuelles_semester(self):
        aktive_module = [m for m in self.studium.module if m.status in ["abgeschlossen", "aktiv", "anerkannt"]]
        if not aktive_module:
            return 1
        return max(m.semester for m in aktive_module)
