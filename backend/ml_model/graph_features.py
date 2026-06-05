from __future__ import annotations

from typing import Optional

import networkx as nx
import numpy as np
import pandas as pd
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler


def compute_graph_metrics(
    df: pd.DataFrame,
    k_neighbors: int = 10,
) -> pd.DataFrame:
    """
    Build a similarity graph over user profiles and compute
    basic graph-based social network analysis metrics.

    Graph construction (theoretical SNA approximation):
    - Each profile is a node.
    - Edges connect k-nearest neighbours in the behavioural space
      defined by followers_count, following_count, and tweet_count.

    Metrics returned (per profile):
    - graph_degree_centrality
    - graph_clustering_coefficient
    - graph_betweenness_centrality
    """
    if df.empty:
        return pd.DataFrame(
            {
                "graph_degree_centrality": [],
                "graph_clustering_coefficient": [],
                "graph_betweenness_centrality": [],
            }
        )

    # Use safe numeric columns (already preprocessed by the caller)
    feature_cols = ["followers_count", "following_count", "tweet_count"]
    for col in feature_cols:
        if col not in df.columns:
            raise ValueError(f"Expected column '{col}' to be present before graph analysis.")

    X = df[feature_cols].astype(float).values

    # Normalise features so distance is meaningful
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    n_samples = X_scaled.shape[0]
    k = min(max(k_neighbors, 2), n_samples - 1) if n_samples > 1 else 1

    G = nx.Graph()
    # Add all nodes corresponding to row indices
    for idx in range(n_samples):
        G.add_node(idx)

    if n_samples > 1:
        nn = NearestNeighbors(n_neighbors=k + 1, metric="euclidean")
        nn.fit(X_scaled)
        distances, indices = nn.kneighbors(X_scaled)

        # For each node, connect to its k nearest neighbours (excluding self).
        for i, neighbors in enumerate(indices):
            for j in neighbors[1:]:
                if i == j:
                    continue
                G.add_edge(i, j)

    # Compute centrality and clustering metrics
    degree_centrality = nx.degree_centrality(G)
    clustering_coeff = nx.clustering(G)

    # Use approximate betweenness for scalability
    if n_samples > 2:
        k_sample = min(100, n_samples)
        betweenness = nx.betweenness_centrality(
            G,
            k=k_sample,
            normalized=True,
            seed=42,
        )
    else:
        betweenness = {node: 0.0 for node in G.nodes()}

    # Map metrics back to the DataFrame index order
    indices = list(range(n_samples))
    metrics_df = pd.DataFrame(
        {
            "graph_degree_centrality": [degree_centrality.get(i, 0.0) for i in indices],
            "graph_clustering_coefficient": [
                clustering_coeff.get(i, 0.0) for i in indices
            ],
            "graph_betweenness_centrality": [betweenness.get(i, 0.0) for i in indices],
        },
        index=df.index,
    )

    return metrics_df

