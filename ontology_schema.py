from pathlib import Path
from typing import Union
from owlready2 import (
    DataProperty,
    FunctionalProperty,
    ObjectProperty,
    Thing,
    get_ontology,
)

# IRI base dell'ontologia
ONTOLOGY_IRI = "http://example.org/ids-mitre-ontology.owl"

# Crea l'ontologia in memoria
onto = get_ontology(ONTOLOGY_IRI)

with onto:
    # --- 1. Classi principali ---
    class NetworkFlow(Thing):
        """Flusso di rete analizzato."""

    class Attack(Thing):
        """Categoria di attacco rilevata."""

    class M_Technique(Thing):
        """Tecnica del framework MITRE ATT&CK."""

    class M_Tactic(Thing):
        """Tattica di MITRE ATT&CK."""

    class Mitigation(Thing):
        """Contromisura difensiva di MITRE ATT&CK."""

    # --- 2. Relazioni (Object Properties) ---
    class classifiedAs(ObjectProperty):
        """Indica come è stato classificato il flusso di rete."""
        domain = [NetworkFlow]
        range = [Attack]

    class mapsToTechnique(ObjectProperty):
        """Collega l'attacco alla tecnica MITRE."""
        domain = [Attack]
        range = [M_Technique]

    class belongsToTactic(ObjectProperty):
        """Collega la tecnica alla tattica MITRE."""
        domain = [M_Technique]
        range = [M_Tactic]

    class mitigatedBy(ObjectProperty):
        """Collega la tecnica alle possibili contromisure."""
        domain = [M_Technique]
        range = [Mitigation]

    # --- 3. Attributi (Data Properties) ---
    class attackLabel(DataProperty, FunctionalProperty):
        """Nome dell'etichetta (es. 'Bot')."""
        domain = [Attack]
        range = [str]

    class mitreId(DataProperty, FunctionalProperty):
        """Identificativo ufficiale MITRE (es. 'T1071', 'M1031')."""
        domain = [M_Technique, Mitigation]
        range = [str]

    class mitreName(DataProperty, FunctionalProperty):
        """Nome esteso in MITRE."""
        domain = [M_Technique, M_Tactic, Mitigation]
        range = [str]

    class confidenceScore(DataProperty, FunctionalProperty):
        """Probabilità/confidenza della predizione del modello ML."""
        domain = [NetworkFlow]
        range = [float]


def save_ontology(output_path: Union[str, Path] = "ontology/ontology_schema.owl") -> Path:
    """Crea la cartella ontology (se non esiste) e salva il file .owl."""
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    onto.save(file=str(target), format="rdfxml")
    return target


if __name__ == "__main__":
    saved_file = save_ontology()
    print(f"Schema ontologico salvato in: {saved_file}")