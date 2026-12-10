"""Objets métier de StudyAdvisor."""
from dataclasses import dataclass, field

@dataclass
class ProfilEtudiant:
    pseudo: str
    matieres: list
    difficultes: list = field(default_factory=list)
    principale: str = ""
    habitudes: list = field(default_factory=list)
    preferences: list = field(default_factory=list)
    minutes_par_jour: int = 60

    def valider(self):
        if not self.pseudo.strip() or not self.matieres:
            raise ValueError("Le pseudo et au moins une matière sont obligatoires.")
        if not 15 <= self.minutes_par_jour <= 480:
            raise ValueError("Le temps quotidien doit être entre 15 et 480 minutes.")
        if self.difficultes and self.principale not in self.difficultes:
            raise ValueError("La difficulté principale doit faire partie des difficultés cochées.")

    def vers_faits(self):
        groupes = {"difficulte": self.difficultes, "matiere": self.matieres,
                   "habitude": self.habitudes, "preference": self.preferences}
        return {f"{cle}:{v}" for cle, valeurs in groupes.items() for v in valeurs}
