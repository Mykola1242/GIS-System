import numpy as np
import pandas as pd
import geopandas as gpd

from shapely.geometry import Point
from sklearn.cluster import KMeans
from sklearn.neighbors import NearestNeighbors


def analyze_banks(banks_projected, n_clusters):
    total_banks = len(banks_projected)

    coords = np.column_stack([
        banks_projected.geometry.x,
        banks_projected.geometry.y
    ])

    banks_projected = banks_projected.copy()

    if total_banks >= 2:
        neighbors_model = NearestNeighbors(n_neighbors=2)
        neighbors_model.fit(coords)

        distances, indices = neighbors_model.kneighbors(coords)

        nearest_distances_m = distances[:, 1]

        banks_projected["nearest_distance_km"] = nearest_distances_m / 1000

        avg_nearest_distance_km = nearest_distances_m.mean() / 1000
        min_nearest_distance_km = nearest_distances_m.min() / 1000
        max_nearest_distance_km = nearest_distances_m.max() / 1000
    else:
        banks_projected["nearest_distance_km"] = 0

        avg_nearest_distance_km = 0
        min_nearest_distance_km = 0
        max_nearest_distance_km = 0

    center_point = banks_projected.geometry.union_all().centroid

    clustered_banks, cluster_centers, cluster_counts = cluster_banks(
        banks_projected=banks_projected,
        n_clusters=n_clusters
    )

    stats = {
        "total_banks": total_banks,
        "avg_nearest_distance_km": round(avg_nearest_distance_km, 3),
        "min_nearest_distance_km": round(min_nearest_distance_km, 3),
        "max_nearest_distance_km": round(max_nearest_distance_km, 3),
        "center_x": round(center_point.x, 3),
        "center_y": round(center_point.y, 3),
        "clusters_count": len(cluster_counts),
        "analysis_crs": str(banks_projected.crs)
    }

    return stats, clustered_banks, cluster_centers, cluster_counts


def cluster_banks(banks_projected, n_clusters):
    banks_projected = banks_projected.copy()

    coords = np.column_stack([
        banks_projected.geometry.x,
        banks_projected.geometry.y
    ])

    actual_clusters = min(n_clusters, len(banks_projected))

    kmeans = KMeans(
        n_clusters=actual_clusters,
        random_state=42,
        n_init=10
    )

    banks_projected["cluster"] = kmeans.fit_predict(coords)

    centers = [
        Point(x, y)
        for x, y in kmeans.cluster_centers_
    ]

    cluster_centers = gpd.GeoDataFrame(
        {
            "cluster": list(range(actual_clusters))
        },
        geometry=centers,
        crs=banks_projected.crs
    )

    cluster_counts = (
        banks_projected
        .groupby("cluster")
        .size()
        .reset_index(name="banks_count")
        .sort_values("banks_count", ascending=False)
    )

    return banks_projected, cluster_centers, cluster_counts