from pathlib import Path

import geopandas as gpd
import osmnx as ox


def load_banks_from_osm(region_name, tags, cache_path):
    cache_path = Path(cache_path)

    if cache_path.exists():
        print(f"Завантаження даних з кешу: {cache_path}")
        return gpd.read_file(cache_path)

    print("Завантаження банківських установ з OpenStreetMap...")

    ox.settings.use_cache = True
    ox.settings.log_console = True

    banks_gdf = ox.features.features_from_place(
        query=region_name,
        tags=tags
    )

    banks_gdf = banks_gdf.reset_index()

    useful_columns = [
        "element_type",
        "osmid",
        "name",
        "brand",
        "operator",
        "amenity",
        "addr:city",
        "addr:street",
        "addr:housenumber",
        "geometry"
    ]

    available_columns = [
        column for column in useful_columns
        if column in banks_gdf.columns
    ]

    banks_gdf = banks_gdf[available_columns].copy()

    cache_path.parent.mkdir(parents=True, exist_ok=True)
    banks_gdf.to_file(cache_path, driver="GeoJSON")

    print(f"Дані збережено у файл: {cache_path}")

    return banks_gdf