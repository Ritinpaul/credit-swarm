"""
Circular Trading Detection using Graph algorithms (Tarjan's strongly connected components).
Designed to process GST B2B invoice data.
"""
from typing import List, Dict, Any
import networkx as nx
from loguru import logger

class CircularTradingDetector:
    def __init__(self, cycle_amount_threshold: float = 1000000.0):
        """
        :param cycle_amount_threshold: Minimum total transaction value in a cycle
                                       to be flagged as circular trading (e.g. 10 Lakhs).
        """
        self.threshold = cycle_amount_threshold
        self.graph = nx.DiGraph()

    def build_graph(self, invoices: List[Dict[str, Any]]) -> None:
        """
        Builds a directed graph from B2B invoices.
        Expected invoice format: {supplier_gstin, buyer_gstin, invoice_val}
        """
        for inv in invoices:
            u = inv["supplier_gstin"]
            v = inv["buyer_gstin"]
            w = inv["invoice_val"]
            
            if self.graph.has_edge(u, v):
                self.graph[u][v]['weight'] += w
                self.graph[u][v]['count'] += 1
            else:
                self.graph.add_edge(u, v, weight=w, count=1)
                
        logger.info(f"[CircularDetector] Graph built with {self.graph.number_of_nodes()} nodes and {self.graph.number_of_edges()} edges.")

    def find_circular_patterns(self) -> List[Dict[str, Any]]:
        """
        Finds strongly connected components (cycles) and analyzes their volume.
        """
        # Form subgraphs of strongly connected components
        sccs = list(nx.strongly_connected_components(self.graph))
        suspicious_cycles = []
        
        for scc in sccs:
            if len(scc) > 1: # A cycle requires at least 2 entities
                subgraph = self.graph.subgraph(scc)
                total_volume = sum(d['weight'] for u, v, d in subgraph.edges(data=True))
                
                if total_volume >= self.threshold:
                    suspicious_cycles.append({
                        "nodes": list(scc),
                        "cycle_length": len(scc),
                        "total_volume_inr": total_volume,
                        "edge_count": subgraph.number_of_edges()
                    })
                    
        # Sort by total volume descending
        suspicious_cycles.sort(key=lambda x: x["total_volume_inr"], reverse=True)
        
        if suspicious_cycles:
            logger.warning(f"[CircularDetector] Detected {len(suspicious_cycles)} suspicious circular trading cycles.")
        else:
            logger.info("[CircularDetector] No significant circular trading cycles detected.")
            
        return suspicious_cycles
