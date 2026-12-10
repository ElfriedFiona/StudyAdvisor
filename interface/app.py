"""Interface CustomTkinter."""
from tkinter import messagebox
import customtkinter as ctk
from domain.models import ProfilEtudiant

def libelle(code):
    return code.replace("_", " ").capitalize()

class Application(ctk.CTk):
    def __init__(self, service):
        super().__init__()
        self.service, self.diagnostic = service, None
        self.title("StudyAdvisor")
        self.geometry("900x650")
        self.onglets = ctk.CTkTabview(self)
        self.onglets.pack(fill="both", expand=True, padx=10, pady=10)
        noms = ["Accueil", "Profil", "Difficultés", "Résultats", "Planning", "Historique"]
        self.pages = {}
        for nom in noms:
            self.pages[nom] = ctk.CTkScrollableFrame(self.onglets.add(nom))
            self.pages[nom].pack(fill="both", expand=True)
        self._accueil()
        self._formulaire()
        self._historique()

    def _texte(self, page, texte, taille=13, gras=False):
        police = ctk.CTkFont(size=taille, weight="bold" if gras else "normal")
        ctk.CTkLabel(page, text=texte, font=police, justify="left", anchor="w",
                     wraplength=780).pack(fill="x", padx=10, pady=3)

    def _bouton(self, page, texte, action):
        ctk.CTkButton(page, text=texte, command=action).pack(anchor="w", padx=10, pady=8)

    def _cases(self, page, titre, valeurs):
        self._texte(page, titre, 15, True)
        cases = {v: ctk.BooleanVar() for v in valeurs}
        for v, var in cases.items():
            ctk.CTkCheckBox(page, text=libelle(v), variable=var).pack(anchor="w", padx=20, pady=2)
        return cases

    def _accueil(self):
        page = self.pages["Accueil"]
        self._texte(page, "StudyAdvisor", 28, True)
        self._texte(page, "Trouvez des méthodes de révision adaptées à votre profil. "
                          "Les recommandations sont des conseils, pas des certitudes.")
        self._bouton(page, "Commencer", lambda: self.onglets.set("Profil"))

    def _formulaire(self):
        voc, page = self.service.base.vocabulaire, self.pages["Profil"]
        self._texte(page, "Pseudo", 15, True)
        self.pseudo = ctk.CTkEntry(page, width=250)
        self.pseudo.pack(anchor="w", padx=10)
        self._texte(page, "Minutes disponibles par jour (15 à 480)", 15, True)
        self.minutes = ctk.CTkEntry(page, width=100)
        self.minutes.insert(0, "60")
        self.minutes.pack(anchor="w", padx=10)
        self.matieres = self._cases(page, "Matières", voc["matieres"])
        self.habitudes = self._cases(page, "Habitudes", voc["habitudes"])
        self.preferences = self._cases(page, "Préférences", voc["preferences"])
        self._bouton(page, "Suivant", lambda: self.onglets.set("Difficultés"))
        page = self.pages["Difficultés"]
        self.difficultes = self._cases(page, "Vos difficultés", voc["difficultes"])
        self._texte(page, "Difficulté principale (parmi les cases cochées)", 15, True)
        self.principale = ctk.CTkOptionMenu(page, values=[libelle(d) for d in voc["difficultes"]])
        self.principale.pack(anchor="w", padx=10)
        self._bouton(page, "Lancer le diagnostic", self._lancer)

    def _lancer(self):
        choisis = lambda cases: [v for v, var in cases.items() if var.get()]
        difficultes = choisis(self.difficultes)
        principale = next((d for d in self.difficultes if libelle(d) == self.principale.get()), "")
        try:
            minutes = int(self.minutes.get())
        except ValueError:
            return messagebox.showerror("Profil", "Le temps doit être un nombre entier.")
        try:
            profil = ProfilEtudiant(self.pseudo.get(), choisis(self.matieres), difficultes,
                                    principale if difficultes else "", choisis(self.habitudes),
                                    choisis(self.preferences), minutes)
            self.afficher(self.service.diagnostiquer(profil))
        except ValueError as erreur:
            return messagebox.showerror("Profil", str(erreur))
        self._historique()

    def _vider(self, nom):
        for element in self.pages[nom].winfo_children():
            element.destroy()
        return self.pages[nom]

    def afficher(self, diagnostic):
        self.diagnostic = diagnostic
        page, planning = self._vider("Résultats"), self._vider("Planning")
        if not diagnostic["recommandations"]:
            self._texte(page, "Aucune règle ne correspond à ce profil. "
                              "Complétez ou modifiez vos informations.")
        for rang, m in enumerate(diagnostic["recommandations"], 1):
            self._texte(page, f"{rang}. {m['nom']} : {m['score']} points", 17, True)
            traitees = ", ".join(map(libelle, m["difficultes"])) or "aucune (préférence)"
            self._texte(page, f"{m['description']}\nUtilité : {m['utilite']}\nDifficultés : {traitees}")
            for r in m["regles"]:
                self._texte(page, f"    {r['id']} : SI {' ET '.join(r['conditions'])} "
                                  f"ALORS {r['conclusion']}. {r['justification']}", 12)
        if diagnostic["recommandations"]:
            self._bouton(page, "Voir le planning", lambda: self.onglets.set("Planning"))
        jour = None
        for s in diagnostic["planning"]:
            if s["jour"] != jour:
                jour = s["jour"]
                self._texte(planning, jour, 16, True)
            self._texte(planning, f"{libelle(s['matiere'])} : {s['methode']} ({s['duree']})")
        self.onglets.set("Résultats")

    def _historique(self):
        page = self._vider("Historique")
        depot = self.service.historique
        if not depot.lister():
            self._texte(page, "Aucun diagnostic enregistré.")
        for identifiant, date, pseudo in depot.lister():
            self._bouton(page, f"{date} : {pseudo}",
                         lambda i=identifiant: self.afficher(depot.charger(i)))
