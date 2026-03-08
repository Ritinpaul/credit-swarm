"""
Graph-Based Entity Linker.
Resolves entity variations across documents (e.g. "ABC Pvt Ltd" vs "ABC Private Limited")
Uses fuzzy matching and builds an interlinked entity graph.
"""
from typing import List, Dict, Set
from loguru import logger
import networkx as nx
import difflib

class EntityLinker:
    def __init__(self, match_threshold: float = 0.85):
        self.threshold = match_threshold
        self.entity_graph = nx.Graph()

    def add_entity_relationship(self, entity1: str, entity2: str, relation_type: str, weight: float = 1.0) -> None:
        """Adds an exact edge to the entity graph."""
        # Clean entities before adding
        e1_clean = self._clean_name(entity1)
        e2_clean = self._clean_name(entity2)
        
        self.entity_graph.add_edge(e1_clean, e2_clean, relation=relation_type, weight=weight)

    def resolve_aliases(self, entity_list: List[str]) -> Dict[str, List[str]]:
        """
        Takes a list of raw entity names found in docs and clusters them into canonical names mapped to their aliases.
        """
        clusters: Dict[str, Set[str]] = {}
        
        for raw_name in entity_list:
            clean_name = self._clean_name(raw_name)
            matched = False
            
            for canonical in clusters.keys():
                similarity = difflib.SequenceMatcher(None, canonical, clean_name).ratio()
                if similarity >= self.threshold:
                    clusters[canonical].add(raw_name)
                    matched = True
                    break
                    
            if not matched:
                # new canonical cluster
                clusters[clean_name] = {raw_name}
                
        # Convert Sets to Lists for JSON serialization
        logger.info(f"[EntityLinker] Resolved {len(entity_list)} entities into {len(clusters)} canonical clusters.")
        return {k: list(v) for k, v in clusters.items()}
        
    def get_related_parties(self, target_entity: str, max_depth: int = 1) -> List[str]:
        """Query the graph to find connected entities (directors, addresses, sister companies)"""
        clean_target = self._clean_name(target_entity)
        if clean_target not in self.entity_graph:
            return []
            
        related = set()
        # Get nodes within N hops
        lengths = nx.single_source_shortest_path_length(self.entity_graph, clean_target, cutoff=max_depth)
        for node, depth in lengths.items():
            if depth > 0: # don't include self
                related.add(node)
                
        return list(related)

    def _clean_name(self, name: str) -> str:
        """Standardizes corporate suffixes for better fuzzy matching."""
        name = str(name).upper().strip()
        replacements = {
            " PRIVATE LIMITED": " PVT LTD",
            " PVT. LTD.": " PVT LTD",
            " LIMITED": " LTD",
            " LTD.": " LTD",
            " INC.": " INC",
            " LLP.": " LLP"
        }
        for old, new in replacements.items():
            name = name.replace(old, new)
        return name
