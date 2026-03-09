"""
Entity Graph Builder — builds the Knowledge Graph from parsed documents.
Extracts named entities (companies, directors, addresses) and links them.
"""
import hashlib
import re
from typing import Any, Dict, List
from loguru import logger
from langchain_core.messages import HumanMessage, SystemMessage

from backend.agents.base_agent import BaseAgent
from backend.core.knowledge_graph import KnowledgeGraph


ENTITY_EXTRACTION_PROMPT = """You are an entity extraction specialist for corporate financial documents.
Extract ALL named entities from the given text.

Output a JSON object with:
{
  "companies": [
    {"name": "Company Name", "cin": "CIN if found", "status": "Active|Dissolved|Unknown", "relation_to_borrower": "subsidiary|associate|promoter_entity|counterparty"}
  ],
  "directors": [
    {"name": "Director Name", "din": "DIN if found", "designation": "MD|Director|CFO|etc", "category": "Executive|Independent|Promoter"}
  ],
  "addresses": [
    {"address": "Full address string", "type": "registered|corporate|plant"}
  ],
  "bank_accounts": [
    {"last4": "1234", "bank": "Bank Name"}
  ],
  "upi_ids": ["vpa@bank"]
}
Extract everything you find. Be thorough."""


class EntityGraphBuilder(BaseAgent):
    agent_name = "Entity Graph Builder"
    agent_layer = "specialist"

    async def run(self, state: Dict[str, Any]) -> Dict[str, Any]:
        company_name = state.get("company_name", "Unknown")
        doc_text     = state.get("parsed_documents_text", "")

        logger.info(f"[EntityGraphBuilder] Building entity graph for: {company_name}")

        kg = KnowledgeGraph()
        main_company_node = kg.add_company(
            cin="MAIN",
            name=company_name,
            status="Active",
        )

        # LLM-based entity extraction
        messages = [
            SystemMessage(content=ENTITY_EXTRACTION_PROMPT),
            HumanMessage(content=f"""
Company: {company_name}

Document text to extract entities from:
{doc_text[:8000]}

Output the JSON with all entities found.
""")
        ]
        response = await self.llm.ainvoke(messages)
        entities_list = self._safe_parse_json(response.content)
        entities = entities_list[0] if isinstance(entities_list, list) and entities_list else {}

        # Add entities to the graph
        for co in entities.get("companies", []):
            co_node = kg.add_company(
                cin=co.get("cin", f"unknown_{co['name'][:10]}"),
                name=co["name"],
                status=co.get("status", "Unknown"),
            )
            kg.link(main_company_node, co_node, relation=co.get("relation_to_borrower", "related_entity"))

        for d in entities.get("directors", []):
            dir_node = kg.add_director(
                din=d.get("din", f"unknown_{d['name'][:10]}"),
                name=d["name"],
                designation=d.get("designation", "Director"),
            )
            kg.link(main_company_node, dir_node, relation="has_director")

        for addr in entities.get("addresses", []):
            addr_hash = hashlib.md5(addr["address"].encode()).hexdigest()[:8]
            addr_node = kg.add_address(addr_hash, addr["address"])
            kg.link(main_company_node, addr_node, relation="has_address")

        for bank in entities.get("bank_accounts", []):
            bank_node = kg.add_bank_account(bank.get("last4", "0000"), bank.get("bank", ""))
            kg.link(main_company_node, bank_node, relation="has_bank_account")

        for upi in entities.get("upi_ids", []):
            upi_node = kg.add_upi(upi)
            kg.link(main_company_node, upi_node, relation="has_upi")

        # Run graph analytics
        summary = kg.get_summary()
        cytoscape_data = kg.to_cytoscape()

        phoenix = kg.detect_phoenix_companies()
        clustering = kg.detect_address_clustering()

        logger.success(
            f"[EntityGraphBuilder] Graph: {summary['total_nodes']} nodes, "
            f"{summary['total_edges']} edges | Phoenix: {len(phoenix)} | Clusters: {len(clustering)}"
        )

        await self.emit_event(
            session_id=state.get("session_id"),
            event_type="knowledge_graph_ready",
            agent_name=self.agent_name,
            agent_layer=self.agent_layer,
            data={
                "graph_summary": summary,
                "cytoscape_data": cytoscape_data,
                "phoenix_alerts": phoenix,
                "address_clusters": clustering,
            },
        )

        return {
            "knowledge_graph_summary": summary,
            "knowledge_graph_cytoscape": cytoscape_data,
            "phoenix_companies": phoenix,
            "graph_builder_done": True,
        }
