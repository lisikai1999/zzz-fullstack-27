from typing import Dict, List, Optional
from sqlalchemy.orm import Session
import networkx as nx

from app.models import TextEntry


class PropagationService:
    def __init__(self, db: Session):
        self.db = db

    def build_graph(self) -> nx.DiGraph:
        G = nx.DiGraph()
        entries = self.db.query(TextEntry).filter(TextEntry.parent_id.isnot(None)).all()
        all_ids = {e.id for e in self.db.query(TextEntry.id).all()}

        for eid in all_ids:
            G.add_node(eid)

        for entry in entries:
            G.add_edge(entry.parent_id, entry.id, type=entry.propagation_type or "repost")

        return G

    def get_graph_data(self, root_id: Optional[int] = None) -> Dict:
        G = self.build_graph()

        if root_id is not None:
            descendants = nx.descendants(G, root_id)
            descendants.add(root_id)
            G = G.subgraph(descendants).copy()

        node_ids = list(G.nodes())
        entries_map = {}
        if node_ids:
            entries = self.db.query(TextEntry).filter(TextEntry.id.in_(node_ids)).all()
            entries_map = {e.id: e for e in entries}

        sentiment_category = {"positive": 0, "neutral": 1, "negative": 2}

        nodes = []
        for nid in G.nodes():
            entry = entries_map.get(nid)
            degree = G.degree(nid)
            nodes.append({
                "id": nid,
                "name": entry.author or f"用户{nid}" if entry else f"用户{nid}",
                "symbolSize": min(10 + degree * 5, 60),
                "category": sentiment_category.get(entry.sentiment_label, 1) if entry else 1,
                "value": degree,
            })

        edges = []
        for src, tgt in G.edges():
            edges.append({"source": str(src), "target": str(tgt)})

        return {"nodes": nodes, "edges": edges}

    def get_key_nodes(self, top_n: int = 10) -> List[Dict]:
        G = self.build_graph()
        if not G.nodes():
            return []

        out_degree = dict(G.out_degree())
        max_degree = max(out_degree.values()) if out_degree else 1

        betweenness = nx.betweenness_centrality(G)

        scores = {}
        for node in G.nodes():
            norm_degree = out_degree.get(node, 0) / max_degree if max_degree > 0 else 0
            b = betweenness.get(node, 0)
            scores[node] = 0.6 * norm_degree + 0.4 * b

        sorted_nodes = sorted(scores.items(), key=lambda x: x[1], reverse=True)[:top_n]

        entries = self.db.query(TextEntry).filter(
            TextEntry.id.in_([n[0] for n in sorted_nodes])
        ).all()
        entries_map = {e.id: e for e in entries}

        result = []
        for node_id, score in sorted_nodes:
            entry = entries_map.get(node_id)
            result.append({
                "id": node_id,
                "author": entry.author if entry else f"用户{node_id}",
                "content_preview": entry.content[:50] if entry else "",
                "out_degree": out_degree.get(node_id, 0),
                "betweenness": round(betweenness.get(node_id, 0), 4),
                "combined_score": round(score, 4),
            })

        return result
