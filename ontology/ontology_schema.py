"""
Definizione dello schema (TBox) della Base Ontologica MITRE ATT&CK.

Qui si costruisce la struttura dell'ontologia tramite owlready2:
1. Definizione della gerarchia delle classi.
2. Definizione delle relazioni tra entità e (attributi).
3. Definizione di eventuali restrizioni o assiomi logici.
4. Salvataggio dello schema ontologico vuoto in ontology/schema.owl.

"""
import owlready2

