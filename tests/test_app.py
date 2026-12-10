import tempfile
import unittest
from pathlib import Path
from database.history_repository import HistoriqueRepository
from domain.models import ProfilEtudiant
from expert_system.knowledge_base import BaseConnaissances
from services.diagnostic_service import ServiceDiagnostic

class TestStudyAdvisor(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        base = BaseConnaissances(Path(__file__).parents[1] / "data" / "knowledge_base.json")
        self.depot = HistoriqueRepository(Path(self.tmp.name) / "t.db")
        self.service = ServiceDiagnostic(base, self.depot)

    def lancer(self, difficultes=(), matiere="gestion", **autres):
        d = list(difficultes)
        return self.service.diagnostiquer(
            ProfilEtudiant("test", [matiere], d, d[0] if d else "", **autres))

    def scores(self, diagnostic):
        return {m["id"]: m["score"] for m in diagnostic["recommandations"]}

    def test_memorisation(self):
        self.assertEqual(self.scores(self.lancer(["memorisation"])), {"M01": 5, "M02": 5})

    def test_concentration(self):
        self.assertEqual(self.scores(self.lancer(["concentration"])), {"M03": 5})

    def test_exemple_du_rapport(self):
        d = self.lancer(["memorisation", "concentration"], "droit",
                        habitudes=["relecture_passive"], preferences=["seances_courtes"])
        self.assertEqual(self.scores(d), {"M02": 8, "M01": 5, "M03": 4})
        self.assertIn("D03", [r["id"] for r in d["recommandations"][0]["regles"]])

    def test_mathematiques(self):
        self.assertEqual(self.scores(self.lancer(["application"], "mathematiques")), {"M05": 7})

    def test_groupe(self):
        self.assertEqual(self.scores(self.lancer(preferences=["groupe"])), {"M07": 1})

    def test_aucune_regle(self):
        self.assertEqual(self.lancer()["recommandations"], [])
        self.assertEqual(self.depot.lister(), [])

    def test_historique(self):
        d = self.lancer(["organisation"])
        self.assertEqual(self.depot.charger(self.depot.lister()[0][0]), d)

    def test_planning(self):
        d = self.lancer(["memorisation"], minutes_par_jour=20)
        self.assertEqual(len(d["planning"]), 6)

if __name__ == "__main__":
    unittest.main()
