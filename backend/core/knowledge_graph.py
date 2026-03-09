"""
Knowledge Graph — NetworkX-based entity graph for corporate relationships.
Tracks: Directors ↔ Companies ↔ Addresses ↔ UPI IDs ↔ Bank Accounts

Special detection:
- Phoenix Companies: Same director restarts after insolvency
- Circular Entity Webs: Clusters of related shell companies
- Temporal snapshots: Track director changes over time
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple, Set

import networkx as nx
from loguru import logger


class KnowledgeGraph:
    """
    Multi-layer knowledge graph for corporate credit intelligence.
    Node types: company, director, address, bank_account, upi_id, phone
    """

    NODE_COLORS = {
        "company":      "#4f46e5",  # indigo
        "director":     "#0891b2",  # cyan
        "address":      "#059669",  # emerald
        "bank_account": "#d97706",  # amber
        "upi_id":       "#7c3aed",  # violet
        "phone":        "#64748b",  # slate
    }

    def __init__(self):
        self.G = nx.Graph()
        self._snapshots: List[Dict] = []

    # ─── Entity Addition ─────────────────────────────────────────────────────

    def add_company(self, cin: str, name: str, **attrs) -> str:
        node_id = f"co:{cin}"
        self.G.add_node(node_id, type="company", cin=cin, name=name, **attrs)
        return node_id

    def add_director(self, din: str, name: str, **attrs) -> str:
        node_id = f"dir:{din}"
        self.G.add_node(node_id, type="director", din=din, name=name, **attrs)
        return node_id

    def add_address(self, address_hash: str, full_address: str) -> str:
        node_id = f"addr:{address_hash}"
        self.G.add_node(node_id, type="address", full_address=full_address)
        return node_id

    def add_bank_account(self, account_num: str, bank_name: str = "") -> str:
        node_id = f"bank:{account_num[-4:]}"  # Mask account for privacy
        self.G.add_node(node_id, type="bank_account", last4=account_num[-4:], bank=bank_name)
        return node_id

    def add_upi(self, upi_id: str) -> str:
        node_id = f"upi:{upi_id}"
        self.G.add_node(node_id, type="upi_id", upi_id=upi_id)
        return node_id

    def link(self, node_a: str, node_b: str, relation: str, **attrs):
        self.G.add_edge(node_a, node_b, relation=relation, **attrs)

    # ─── Analysis ──────────────────────────────────────────────────────────

    def find_common_directors(self, threshold: int = 5) -> List[Dict]:
        """Find directors connected to more than N companies (shell indicator)."""
        suspicious = []
        for node in self.G.nodes:
            if self.G.nodes[node].get("type") != "director":
                continue
            company_links = [
                n for n in self.G.neighbors(node)
                if self.G.nodes[n].get("type") == "company"
            ]
            if len(company_links) >= threshold:
                suspicious.append({
                    "director": self.G.nodes[node].get("name"),
                    "din": self.G.nodes[node].get("din"),
                    "companies_count": len(company_links),
                    "companies": [self.G.nodes[co].get("name", co) for co in company_links],
                    "risk_flag": "SHELL_COMPANY_PATTERN",
                })
        return suspicious

    def detect_phoenix_companies(self) -> List[Dict]:
        """
        Phoenix Company: A director from an insolvent/struck-off company
        who starts a new company with similar name/sector.
        """
        phoenix_alerts = []
        director_nodes = [n for n in self.G.nodes if self.G.nodes[n].get("type") == "director"]

        for dir_node in director_nodes:
            companies = list(self.G.neighbors(dir_node))
            company_data = [self.G.nodes[c] for c in companies if self.G.nodes[c].get("type") == "company"]

            # Look for any struck-off companies
            struck_off = [c for c in company_data if c.get("status", "").lower() in ("struck off", "dissolved", "under liquidation")]
            active = [c for c in company_data if c.get("status", "").lower() == "active"]

            if struck_off and active:
                phoenix_alerts.append({
                    "director": self.G.nodes[dir_node].get("name"),
                    "din": self.G.nodes[dir_node].get("din"),
                    "struck_off_companies": [c.get("name") for c in struck_off],
                    "active_companies": [c.get("name") for c in active],
                    "risk_type": "PHOENIX_COMPANY",
                    "severity": "HIGH",
                    "description": (
                        f"Director linked to {len(struck_off)} dissolved/struck-off entities "
                        f"and {len(active)} active companies. Phoenix company pattern suspected."
                    ),
                })

        return phoenix_alerts

    def find_circular_relationships(self) -> List[List[str]]:
        """Find cycles in the corporate relationship graph (shell web)."""
        try:
            cycles = list(nx.simple_cycles(self.G.to_directed()))
            return [c for c in cycles if len(c) >= 3]
        except Exception:
            return []

    def detect_address_clustering(self, min_co_at_address: int = 3) -> List[Dict]:
        """Multiple companies at same address — classic shell indicator."""
        alerts = []
        for node in self.G.nodes:
            if self.G.nodes[node].get("type") != "address":
                continue
            co_at_address = [
                n for n in self.G.neighbors(node)
                if self.G.nodes[n].get("type") == "company"
            ]
            if len(co_at_address) >= min_co_at_address:
                alerts.append({
                    "address": self.G.nodes[node].get("full_address"),
                    "companies": [self.G.nodes[c].get("name") for c in co_at_address],
                    "count": len(co_at_address),
                    "risk_flag": "ADDRESS_CLUSTERING",
                    "severity": "MEDIUM",
                })
        return alerts

    def get_summary(self) -> Dict[str, Any]:
        """Return a summary of the knowledge graph for the frontend."""
        common_directors = self.find_common_directors()
        phoenix          = self.detect_phoenix_companies()
        address_clusters = self.detect_address_clustering()
        cycles           = self.find_circular_relationships()

        return {
            "total_nodes":       self.G.number_of_nodes(),
            "total_edges":       self.G.number_of_edges(),
            "companies":         sum(1 for n, d in self.G.nodes(data=True) if d.get("type") == "company"),
            "directors":         sum(1 for n, d in self.G.nodes(data=True) if d.get("type") == "director"),
            "common_directors":  common_directors,
            "phoenix_alerts":    phoenix,
            "address_clusters":  address_clusters,
            "circular_webs":     len(cycles),
            "overall_risk": (
                "HIGH" if (phoenix or common_directors) else
                "MEDIUM" if address_clusters else
                "LOW"
            ),
        }

    def to_cytoscape(self) -> Dict[str, Any]:
        """Convert graph to Cytoscape.js format for the React frontend."""
        elements = []
        for node, data in self.G.nodes(data=True):
            elements.append({
                "data": {
                    "id": node,
                    "label": data.get("name", data.get("full_address", node)),
                    "type": data.get("type", "unknown"),
                    "color": self.NODE_COLORS.get(data.get("type", ""), "#94a3b8"),
                    **{k: v for k, v in data.items() if k not in ("name", "type")},
                }
            })
        for u, v, data in self.G.edges(data=True):
            elements.append({
                "data": {
                    "id": f"{u}--{v}",
                    "source": u,
                    "target": v,
                    "relation": data.get("relation", "linked_to"),
                }
            })
        return {"elements": elements}

    def save(self, path: str):
        data = nx.node_link_data(self.G)
        Path(path).write_text(json.dumps(data, indent=2))

    @classmethod
    def load(cls, path: str) -> "KnowledgeGraph":
        kg = cls()
        data = json.loads(Path(path).read_text())
        kg.G = nx.node_link_graph(data)
        return kg
