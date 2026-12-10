"""Orchestration d'un diagnostic."""
from dataclasses import asdict
from expert_system.inference_engine import MoteurInference
from expert_system.scoring import classer
from services.planning_service import generer

class ServiceDiagnostic:
    def __init__(self, base, historique):
        self.base, self.historique = base, historique

    def diagnostiquer(self, profil):
        profil.valider()
        faits = profil.vers_faits()
        trace = MoteurInference(self.base).inferer(faits)
        recos = classer(self.base, trace, profil.principale)
        diagnostic = {"profil": asdict(profil), "recommandations": recos,
                      "planning": generer(recos, profil)}
        if recos:
            self.historique.enregistrer(diagnostic)
        return diagnostic
