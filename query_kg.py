from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple, Union

from owlready2 import default_world, get_ontology

ONTOLOGY_IRI = "http://example.org/ids-mitre-ontology.owl"


def _format_table(headers: Sequence[str], rows: Sequence[Sequence[Any]]) -> str:
    """Formatta i risultati in una tabella ASCII leggibile a console."""
    if not rows:
        return "(nessun risultato)"

    str_rows = [["" if v is None else str(v) for v in r] for r in rows]
    widths = [len(h) for h in headers]
    for r in str_rows:
        for i, cell in enumerate(r):
            widths[i] = max(widths[i], len(cell))

    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    header_line = "| " + " | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)) + " |"

    lines = [sep, header_line, sep]
    for r in str_rows:
        lines.append("| " + " | ".join(r[i].ljust(widths[i]) for i, _ in enumerate(headers)) + " |")
    lines.append(sep)
    return "\n".join(lines)


def _sparql(query: str) -> List[List[Any]]:
    """Esegue una query SPARQL su default_world e normalizza i valori."""
    results = list(default_world.sparql(query))
    normalized: List[List[Any]] = []
    for row in results:
        vals: List[Any] = []
        for item in row:
            if hasattr(item, "name"):
                vals.append(item.name)
            else:
                vals.append(item)
        normalized.append(vals)
    return normalized


def _first_prop(entity: Any, attr: str, default: Any = "") -> Any:
    val = getattr(entity, attr, None)
    if isinstance(val, list):
        return val[0] if val else default
    return default if val is None else val


def _escape_sparql_literal(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def query_mitigations_for_flow_or_attack(
    onto: Any,
    iri_prefix: str = ONTOLOGY_IRI,
    flow_id: Optional[str] = None,
    attack_label: Optional[str] = None,
) -> List[List[Any]]:
    """1. Mitigazioni per un NetworkFlow o per una specifica etichetta di attacco."""
    target_flow_name = None
    if flow_id:
        target_flow_name = flow_id if flow_id.startswith("Flow_") else f"Flow_{flow_id}"

    try:
        if target_flow_name:
            query = f"""
            SELECT DISTINCT ?flow ?label ?techId ?techName ?mitId ?mitName
            WHERE {{
                ?flow a <{iri_prefix}#NetworkFlow> ;
                      <{iri_prefix}#classifiedAs> ?attack .
                OPTIONAL {{ ?attack <{iri_prefix}#attackLabel> ?label . }}
                OPTIONAL {{
                    ?attack <{iri_prefix}#mapsToTechnique> ?tech .
                    OPTIONAL {{ ?tech <{iri_prefix}#mitreId> ?techId . }}
                    OPTIONAL {{ ?tech <{iri_prefix}#mitreName> ?techName . }}
                    OPTIONAL {{
                        ?tech <{iri_prefix}#mitigatedBy> ?mit .
                        OPTIONAL {{ ?mit <{iri_prefix}#mitreId> ?mitId . }}
                        OPTIONAL {{ ?mit <{iri_prefix}#mitreName> ?mitName . }}
                    }}
                }}
            }}
            """
            rows = []
            for flow_name, label, tech_id, tech_name, mit_id, mit_name in _sparql(query):
                if flow_name == target_flow_name:
                    rows.append([flow_name, label, tech_id, tech_name, mit_id, mit_name])
            if rows:
                return sorted(rows, key=lambda r: (str(r[1]), str(r[2]), str(r[4])))
        else:
            label_filter = ""
            if attack_label:
                safe = _escape_sparql_literal(attack_label)
                label_filter = f'FILTER (?label = "{safe}")'
            query = f"""
            SELECT DISTINCT ?label ?techId ?techName ?mitId ?mitName
            WHERE {{
                ?attack a <{iri_prefix}#Attack> .
                OPTIONAL {{ ?attack <{iri_prefix}#attackLabel> ?label . }}
                {label_filter}
                OPTIONAL {{
                    ?attack <{iri_prefix}#mapsToTechnique> ?tech .
                    OPTIONAL {{ ?tech <{iri_prefix}#mitreId> ?techId . }}
                    OPTIONAL {{ ?tech <{iri_prefix}#mitreName> ?techName . }}
                    OPTIONAL {{
                        ?tech <{iri_prefix}#mitigatedBy> ?mit .
                        OPTIONAL {{ ?mit <{iri_prefix}#mitreId> ?mitId . }}
                        OPTIONAL {{ ?mit <{iri_prefix}#mitreName> ?mitName . }}
                    }}
                }}
            }}
            """
            rows = [["-", r[0], r[1], r[2], r[3], r[4]] for r in _sparql(query)]
            if rows:
                return sorted(rows, key=lambda r: (str(r[1]), str(r[2]), str(r[4])))
    except Exception:
        pass

    # Fallback Python su istanze owlready2
    rows = []
    if target_flow_name:
        flows = [f for f in onto.NetworkFlow.instances() if f.name == target_flow_name]
        for flow in flows:
            for attack in getattr(flow, "classifiedAs", []):
                label = _first_prop(attack, "attackLabel", attack.name)
                techs = getattr(attack, "mapsToTechnique", [])
                if not techs:
                    rows.append([flow.name, label, "", "", "", ""])
                for tech in techs:
                    t_id = _first_prop(tech, "mitreId", "")
                    t_name = _first_prop(tech, "mitreName", tech.name)
                    mits = getattr(tech, "mitigatedBy", [])
                    if not mits:
                        rows.append([flow.name, label, t_id, t_name, "", ""])
                    for mit in mits:
                        m_id = _first_prop(mit, "mitreId", "")
                        m_name = _first_prop(mit, "mitreName", mit.name)
                        rows.append([flow.name, label, t_id, t_name, m_id, m_name])
    else:
        for attack in onto.Attack.instances():
            label = _first_prop(attack, "attackLabel", attack.name)
            if attack_label and label != attack_label:
                continue
            techs = getattr(attack, "mapsToTechnique", [])
            if not techs:
                rows.append(["-", label, "", "", "", ""])
            for tech in techs:
                t_id = _first_prop(tech, "mitreId", "")
                t_name = _first_prop(tech, "mitreName", tech.name)
                mits = getattr(tech, "mitigatedBy", [])
                if not mits:
                    rows.append(["-", label, t_id, t_name, "", ""])
                for mit in mits:
                    m_id = _first_prop(mit, "mitreId", "")
                    m_name = _first_prop(mit, "mitreName", mit.name)
                    rows.append(["-", label, t_id, t_name, m_id, m_name])
    return sorted(rows, key=lambda r: (str(r[1]), str(r[2]), str(r[4])))


def query_flows_by_tactic(onto: Any, iri_prefix: str = ONTOLOGY_IRI) -> List[List[Any]]:
    """2. Conta quanti flussi di rete rilevati appartengono a ciascuna tattica MITRE."""
    try:
        query = f"""
        SELECT ?tacticName (COUNT(DISTINCT ?flow) AS ?flowCount)
        WHERE {{
            ?flow a <{iri_prefix}#NetworkFlow> ;
                  <{iri_prefix}#classifiedAs> ?attack .
            ?attack <{iri_prefix}#mapsToTechnique> ?tech .
            ?tech <{iri_prefix}#belongsToTactic> ?tactic .
            OPTIONAL {{ ?tactic <{iri_prefix}#mitreName> ?tacticName . }}
        }}
        GROUP BY ?tactic ?tacticName
        ORDER BY DESC(?flowCount)
        """
        rows = _sparql(query)
        if rows:
            return rows
    except Exception:
        pass

    counts: Dict[str, set] = defaultdict(set)
    for flow in onto.NetworkFlow.instances():
        for attack in getattr(flow, "classifiedAs", []):
            for tech in getattr(attack, "mapsToTechnique", []):
                for tactic in getattr(tech, "belongsToTactic", []):
                    t_name = _first_prop(tactic, "mitreName", tactic.name)
                    counts[t_name].add(flow.name)
    return sorted([[k, len(v)] for k, v in counts.items()], key=lambda r: (-r[1], r[0]))


def query_high_confidence_flows(
    onto: Any,
    iri_prefix: str = ONTOLOGY_IRI,
    min_confidence: float = 0.90,
) -> List[List[Any]]:
    """3. Flussi con confidenceScore > min_confidence, attacco, tecnica e mitigazioni."""
    try:
        query = f"""
        SELECT DISTINCT ?flow ?conf ?label ?techId ?techName ?mitId ?mitName
        WHERE {{
            ?flow a <{iri_prefix}#NetworkFlow> ;
                  <{iri_prefix}#confidenceScore> ?conf ;
                  <{iri_prefix}#classifiedAs> ?attack .
            FILTER (?conf > {min_confidence})
            OPTIONAL {{ ?attack <{iri_prefix}#attackLabel> ?label . }}
            OPTIONAL {{
                ?attack <{iri_prefix}#mapsToTechnique> ?tech .
                OPTIONAL {{ ?tech <{iri_prefix}#mitreId> ?techId . }}
                OPTIONAL {{ ?tech <{iri_prefix}#mitreName> ?techName . }}
                OPTIONAL {{
                    ?tech <{iri_prefix}#mitigatedBy> ?mit .
                    OPTIONAL {{ ?mit <{iri_prefix}#mitreId> ?mitId . }}
                    OPTIONAL {{ ?mit <{iri_prefix}#mitreName> ?mitName . }}
                }}
            }}
        }}
        """
        raw_rows = _sparql(query)
        if raw_rows:
            grouped: Dict[Tuple[str, Any, Any, Any, Any], List[str]] = {}
            order: List[Tuple[str, Any, Any, Any, Any]] = []
            for flow_name, conf, label, tech_id, tech_name, mit_id, mit_name in raw_rows:
                key = (flow_name, conf, label, tech_id, tech_name)
                if key not in grouped:
                    grouped[key] = []
                    order.append(key)
                if mit_id:
                    mit_str = f"{mit_id} ({mit_name})" if mit_name else str(mit_id)
                    if mit_str not in grouped[key]:
                        grouped[key].append(mit_str)
            order.sort(key=lambda k: (-(float(k[1]) if k[1] is not None else -1.0), str(k[0])))
            return [[k[0], k[1], k[2], k[3], k[4], ", ".join(grouped[k])] for k in order]
    except Exception:
        pass

    rows = []
    for flow in onto.NetworkFlow.instances():
        conf = _first_prop(flow, "confidenceScore", None)
        if conf is None or float(conf) <= min_confidence:
            continue
        for attack in getattr(flow, "classifiedAs", []):
            label = _first_prop(attack, "attackLabel", attack.name)
            techs = getattr(attack, "mapsToTechnique", []) or [None]
            for tech in techs:
                t_id = _first_prop(tech, "mitreId", "") if tech else ""
                t_name = _first_prop(tech, "mitreName", "") if tech else ""
                mits = []
                if tech:
                    for mit in getattr(tech, "mitigatedBy", []):
                        m_id = _first_prop(mit, "mitreId", mit.name)
                        m_name = _first_prop(mit, "mitreName", "")
                        mits.append(f"{m_id} ({m_name})" if m_name else str(m_id))
                rows.append([flow.name, float(conf), label, t_id, t_name, ", ".join(sorted(set(mits)))])
    return sorted(rows, key=lambda r: (-r[1], r[0]))


def query_top_mitigations(onto: Any, iri_prefix: str = ONTOLOGY_IRI) -> List[List[Any]]:
    """4. Contromisure che coprono il maggior numero di attacchi rilevati nel traffico."""
    try:
        query = f"""
        SELECT ?mit ?mitId ?mitName (COUNT(DISTINCT ?attack) AS ?attackCount) (COUNT(DISTINCT ?flow) AS ?flowCount)
        WHERE {{
            ?flow a <{iri_prefix}#NetworkFlow> ;
                  <{iri_prefix}#classifiedAs> ?attack .
            ?attack <{iri_prefix}#mapsToTechnique> ?tech .
            ?tech <{iri_prefix}#mitigatedBy> ?mit .
            OPTIONAL {{ ?mit <{iri_prefix}#mitreId> ?mitId . }}
            OPTIONAL {{ ?mit <{iri_prefix}#mitreName> ?mitName . }}
        }}
        GROUP BY ?mit ?mitId ?mitName
        ORDER BY DESC(?attackCount) DESC(?flowCount)
        """
        rows = _sparql(query)
        if rows:
            return [[r[1], r[2], r[3], r[4]] for r in rows]
    except Exception:
        pass

    attacks_by_mit: Dict[str, set] = defaultdict(set)
    flows_by_mit: Dict[str, set] = defaultdict(set)
    names_by_mit: Dict[str, Tuple[str, str]] = {}

    for flow in onto.NetworkFlow.instances():
        for attack in getattr(flow, "classifiedAs", []):
            for tech in getattr(attack, "mapsToTechnique", []):
                for mit in getattr(tech, "mitigatedBy", []):
                    m_id = _first_prop(mit, "mitreId", mit.name)
                    m_name = _first_prop(mit, "mitreName", mit.name)
                    names_by_mit[mit.name] = (m_id, m_name)
                    attacks_by_mit[mit.name].add(attack.name)
                    flows_by_mit[mit.name].add(flow.name)

    out = [
        [
            names_by_mit[k][0],
            names_by_mit[k][1],
            len(attacks_by_mit[k]),
            len(flows_by_mit[k]),
        ]
        for k in names_by_mit
    ]
    return sorted(out, key=lambda r: (-r[2], -r[3], r[0]))


def run_queries(
    kg_path: Union[str, Path] = "ontology/populated_kg.owl",
    sample_flow_id: Optional[str] = "flow_001",
    sample_attack_label: str = "DoS Hulk",
    min_confidence: float = 0.90,
) -> None:
    onto_file = Path(kg_path)
    if not onto_file.exists():
        raise FileNotFoundError(f"File KG non trovato: {onto_file}. Esegui prima populate_kg.py.")

    onto = get_ontology(str(onto_file.resolve())).load()
    iri_prefix = onto.base_iri.rstrip("#/")

    print("\n=== 1. MITIGAZIONI PER FLUSSO / ATTACCO ===")
    rows_1 = (
        query_mitigations_for_flow_or_attack(onto=onto, iri_prefix=iri_prefix, flow_id=sample_flow_id)
        if sample_flow_id
        else []
    )
    if not rows_1:
        rows_1 = query_mitigations_for_flow_or_attack(
            onto=onto, iri_prefix=iri_prefix, attack_label=sample_attack_label
        )
    print(_format_table(["Flow", "Attack", "Tech ID", "Technique", "Mit ID", "Mitigation"], rows_1))

    print("\n=== 2. FLUSSI PER TATTICA MITRE ===")
    rows_2 = query_flows_by_tactic(onto=onto, iri_prefix=iri_prefix)
    print(_format_table(["Tactic", "Flows"], rows_2))

    print(f"\n=== 3. FLUSSI CON CONFIDENCE > {min_confidence:.2f} ===")
    rows_3 = query_high_confidence_flows(onto=onto, iri_prefix=iri_prefix, min_confidence=min_confidence)
    print(_format_table(["Flow", "Confidence", "Attack", "Tech ID", "Technique", "Mitigations"], rows_3))

    print("\n=== 4. CONTROMISURE PIU' CRITICHE (COPERTURA ATTACCHI) ===")
    rows_4 = query_top_mitigations(onto=onto, iri_prefix=iri_prefix)
    print(_format_table(["Mit ID", "Mitigation", "Attacks", "Flows"], rows_4))


if __name__ == "__main__":
    run_queries()
