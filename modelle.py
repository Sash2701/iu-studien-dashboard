import json

class AbstraktesModul:
    def __init__(self, titel, status, semester):
        self.titel = titel
        self.status = status
        self.semester = semester

class BenotetesModul(AbstraktesModul):
    def __init__(self, titel, status, semester, note):
        super().__init__(titel, status, semester)
        self.note = note

class UnbenotetesModul(AbstraktesModul):
    def __init__(self, titel, status, semester):
        super().__init__(titel, status, semester)

class Studiengang:
    def __init__(self, titel, ziel_schnitt):
        self.titel = titel
        self.ziel_schnitt = ziel_schnitt
        self.module = []

class Daten_verwalten:
    def __init__(self, dateipfad="daten.json"):
        self.dateipfad = dateipfad

    def lade_daten(self):
        try:
            with open(self.dateipfad, 'r', encoding='utf-8') as f:
                d = json.load(f)
            s = Studiengang(d["studiengang_titel"], d["ziel_schnitt"])

            for m in d["module"]:
                # Semester sicher laden (falls es None ist, nehmen wir 1 an)
                sem = m.get("semester") or 1 

                if m["typ"] == "benotet":
                    s.module.append(BenotetesModul(m["titel"], m["status"], sem, m.get("note")))
                else:
                    s.module.append(UnbenotetesModul(m["titel"], m["status"], sem))
            return s
        except Exception as e:
            print(f"Fehler beim Laden: {e}")
            return Studiengang("Fehler beim Laden", 2.4)
