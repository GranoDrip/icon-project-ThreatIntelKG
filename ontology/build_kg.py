"""
Popolamento degli individui della Base Ontologica MITRE ATT&CK.

Carica lo schema ontologico (ontology/schema.owl) e popola il Knowledge Graph:
    1. Caricamento dei dati MITRE ATT&CK e del mapping con le etichette del dataset CIC-IDS2017.
    2. Creazione degli individui per Attacchi, Tattiche, Tecniche e Mitigazioni.
    3. Collegamento degli individui tramite le ObjectProperty definite nello schema.
    4. Salvataggio dell'ontologia completa e popolata in ontology/cti_base.owl.

"""