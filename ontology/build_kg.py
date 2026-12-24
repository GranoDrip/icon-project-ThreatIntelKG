"""
Popolamento degli individui della Base Ontologica MITRE ATT&CK.

Carica lo schema ontologico (ontology/schema.owl) e popola il Knowledge Graph:
    1. Caricamento dei dati MITRE ATT&CK e del mapping con le etichette del dataset CIC-IDS2017.
    2. Creazione degli individui per Attacchi, Tattiche, Tecniche e Mitigazioni.
    3. Collegamento degli individui tramite le ObjectProperty definite nello schema.
    4. Salvataggio dell'ontologia completa e popolata in ontology/cti_base.owl.

"""

import csv
import json
import re
from pathlib import Path
from typing import Dict, Union

from owlready2 import Thing

from ontology import ontology_schema


def _sanitize_iri_name(value: str) -> str:
    """Converte una stringa in un identificatore valido e leggibile per l'IRI OWL."""
    cleaned = re.sub(r"[^A-Za-z0-9_]+", "_", value.strip())
    cleaned = re.sub(r"_+", "_", cleaned).strip("_")
    return cleaned or "Entity"


def populate_knowledge_graph(
    # TODO: Metterci delle costanti
    mapping_path: Union[str, Path] = "data/mitre_mapping.json",
    predictions_path: Union[str, Path] = "data/predictions.csv",
    output_path: Union[str, Path] = "ontology/populated_kg.owl",
    skip_benign: bool = True,
) -> Path:
    """Popola il Knowledge Graph unendo mitre_mapping.json e predictions.csv."""

    mapping_file = Path(mapping_path) # File con tutti gli attacchi rilevati (mitre_mapping.json)

    predictions_file = Path(predictions_path) # File generato dai / dal modello con le predizioni su che tipo di attacco si tratta

    with mapping_file.open("r", encoding="utf-8") as f:
        mitre_mapping: Dict[str, dict] = json.load(f)

    onto = ontology_schema.onto

    attacks_by_label: Dict[str, Thing] = {}
    tactics_by_name: Dict[str, Thing] = {}
    techniques_by_id: Dict[str, Thing] = {}
    mitigations_by_id: Dict[str, Thing] = {}

    with onto:
        # 1. Popolamento entità MITRE e Attack con deduplicazione
        for label, info in mitre_mapping.items():
            if skip_benign and label.strip().upper() == "BENIGN":
                continue

            attack_iri = f"Attack_{_sanitize_iri_name(label)}"
            attack_inst = attacks_by_label.get(label)
            if attack_inst is None:
                attack_inst = onto.Attack(attack_iri)
                attack_inst.attackLabel = label
                attacks_by_label[label] = attack_inst

            # Tattica (deduplicata per nome)
            tactic_name = info.get("tactic", "").strip()
            tactic_inst = None
            if tactic_name:
                tactic_inst = tactics_by_name.get(tactic_name)
                if tactic_inst is None:
                    tactic_iri = f"Tactic_{_sanitize_iri_name(tactic_name)}"
                    tactic_inst = onto.M_Tactic(tactic_iri)
                    tactic_inst.mitreName = tactic_name
                    tactics_by_name[tactic_name] = tactic_inst

            # Tecnica (deduplicata per technique_id)
            tech_id = info.get("technique_id", "").strip()
            tech_name = info.get("technique_name", "").strip()
            tech_inst = None
            if tech_id:
                tech_inst = techniques_by_id.get(tech_id)
                if tech_inst is None:
                    tech_iri = f"Technique_{_sanitize_iri_name(tech_id)}"
                    tech_inst = onto.M_Technique(tech_iri)
                    tech_inst.mitreId = tech_id
                    if tech_name:
                        tech_inst.mitreName = tech_name
                    techniques_by_id[tech_id] = tech_inst

                attack_inst.mapsToTechnique.append(tech_inst)
                if tactic_inst is not None and tactic_inst not in tech_inst.belongsToTactic:
                    tech_inst.belongsToTactic.append(tactic_inst)

            # Mitigazioni (deduplicate per id)
            for mitigation in info.get("mitigations", []):
                mit_id = str(mitigation.get("id", "")).strip()
                mit_name = str(mitigation.get("name", "")).strip()
                if not mit_id:
                    continue

                mit_inst = mitigations_by_id.get(mit_id)
                if mit_inst is None:
                    mit_iri = f"Mitigation_{_sanitize_iri_name(mit_id)}"
                    mit_inst = onto.Mitigation(mit_iri)
                    mit_inst.mitreId = mit_id
                    if mit_name:
                        mit_inst.mitreName = mit_name
                    mitigations_by_id[mit_id] = mit_inst

                if tech_inst is not None and mit_inst not in tech_inst.mitigatedBy:
                    tech_inst.mitigatedBy.append(mit_inst)

        # 2. Popolamento flussi di rete da predictions.csv
        flows_created = 0
        skipped_unknown_labels = set()

        # CHE COSA CAZZO VUOL DIRE STA ROBA
        with predictions_file.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                flow_id = (row.get("flow_id") or "").strip()
                predicted_label = (row.get("predicted_label") or "").strip()
                confidence_raw = (row.get("confidence_score") or "").strip()

                if not flow_id or not predicted_label:
                    continue
                if skip_benign and predicted_label.upper() == "BENIGN":
                    continue

                attack_inst = attacks_by_label.get(predicted_label)
                if attack_inst is None:
                    skipped_unknown_labels.add(predicted_label)
                    continue

                flow_iri = f"Flow_{_sanitize_iri_name(flow_id)}"
                flow_inst = onto.NetworkFlow(flow_iri)
                if confidence_raw:
                    flow_inst.confidenceScore = float(confidence_raw)
                flow_inst.classifiedAs.append(attack_inst)
                flows_created += 1

    # 3. Salvataggio Knowledge Graph popolato (.owl non versionato)
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    onto.save(file=str(target), format="rdfxml")

    print(
        f"KG salvato in {target} | "
        f"Attack: {len(attacks_by_label)}, "
        f"M_Technique: {len(techniques_by_id)}, "
        f"M_Tactic: {len(tactics_by_name)}, "
        f"Mitigation: {len(mitigations_by_id)}, "
        f"NetworkFlow: {flows_created}"
    )
    if skipped_unknown_labels:
        print(f"Attenzione - etichette non presenti in mitre_mapping.json: {sorted(skipped_unknown_labels)}")

    return target


if __name__ == "__main__":
    populate_knowledge_graph()