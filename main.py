"""Point d'entrée de StudyAdvisor."""
import sys
from pathlib import Path
from database.history_repository import HistoriqueRepository
from expert_system.knowledge_base import BaseConnaissances
from interface.app import Application
from services.diagnostic_service import ServiceDiagnostic

def main():
    racine = Path(sys.executable if getattr(sys, "frozen", False) else __file__).resolve().parent
    base = BaseConnaissances(racine / "data" / "knowledge_base.json")
    try:
        historique = HistoriqueRepository(racine / "data" / "history.db")
    except Exception:  # dossier protégé en écriture
        historique = HistoriqueRepository(Path.home() / "studyadvisor_history.db")
    Application(ServiceDiagnostic(base, historique)).mainloop()

if __name__ == "__main__":
    main()
