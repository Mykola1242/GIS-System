def prepare_bank_points(banks_gdf):
    banks_gdf = banks_gdf.copy()

    if banks_gdf.empty:
        raise ValueError("Дані про банки порожні.")

    if banks_gdf.crs is None:
        banks_gdf = banks_gdf.set_crs("EPSG:4326")

    banks_gdf = banks_gdf[
        banks_gdf.geometry.notna() & ~banks_gdf.geometry.is_empty
    ].copy()

    banks_gdf["geometry"] = banks_gdf.geometry.representative_point()

    if "name" not in banks_gdf.columns:
        banks_gdf["name"] = "Без назви"
    else:
        banks_gdf["name"] = banks_gdf["name"].fillna("Без назви")

    banks_gdf["lon"] = banks_gdf.geometry.x
    banks_gdf["lat"] = banks_gdf.geometry.y

    banks_gdf["lon_round"] = banks_gdf["lon"].round(6)
    banks_gdf["lat_round"] = banks_gdf["lat"].round(6)

    banks_gdf = banks_gdf.drop_duplicates(
        subset=["name", "lon_round", "lat_round"]
    )

    banks_gdf = banks_gdf.drop(columns=["lon_round", "lat_round"])

    return banks_gdf


def project_for_analysis(banks_gdf):
    analysis_crs = banks_gdf.estimate_utm_crs()
    banks_projected = banks_gdf.to_crs(analysis_crs)

    return banks_projected