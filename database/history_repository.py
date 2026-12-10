"""Historique local SQLite."""
import json
import sqlite3
from contextlib import closing
from datetime import datetime

class HistoriqueRepository:
    def __init__(self, chemin):
        self.chemin = chemin
        self._executer("CREATE TABLE IF NOT EXISTS diagnostic("
                       "id INTEGER PRIMARY KEY, date_creation TEXT, pseudo TEXT, contenu TEXT)")

    def _executer(self, sql, valeurs=()):
        with closing(sqlite3.connect(self.chemin)) as cnx, cnx:
            return cnx.execute(sql, valeurs).fetchall()

    def enregistrer(self, diagnostic):
        self._executer("INSERT INTO diagnostic(date_creation, pseudo, contenu) VALUES(?,?,?)",
                       (datetime.now().strftime("%d/%m/%Y %H:%M"), diagnostic["profil"]["pseudo"],
                        json.dumps(diagnostic, ensure_ascii=False)))

    def lister(self):
        return self._executer("SELECT id, date_creation, pseudo FROM diagnostic ORDER BY id DESC")

    def charger(self, identifiant):
        lignes = self._executer("SELECT contenu FROM diagnostic WHERE id=?", (identifiant,))
        return json.loads(lignes[0][0])
