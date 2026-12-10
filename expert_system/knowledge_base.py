"""Chargement et validation de la base de connaissances JSON."""
import json

class BaseConnaissances:
    def __init__(self, chemin):
        with open(chemin, encoding="utf-8") as f:
            donnees = json.load(f)
        self.vocabulaire = donnees["vocabulaire"]
        self.poids = donnees["poids"]
        self.methodes = {m["id"]: m for m in donnees["methodes"]}
        self.regles = donnees["regles"]
        ids = [r["id"] for r in self.regles]
        if len(ids) != len(set(ids)):
            raise ValueError("Identifiants de règles en double.")
        for r in self.regles:
            genre, _, valeur = r["conclusion"].partition(":")
            if not r["conditions"] or (genre in ("propose", "renforce") and valeur not in self.methodes):
                raise ValueError(f"Règle invalide : {r['id']}")
