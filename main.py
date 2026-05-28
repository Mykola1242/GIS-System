from pathlib import Path

import pandas as pd

from config import (
    REGION_NAME,
    DATA_DIR,
    OUTPUT_DIR,
    BANK_TAGS,
    N_CLUSTERS,
    WEB_CRS
)

from data_loader import load_banks_from_osm
from geo_processor import prepare_bank_points, project_for_analysis
from analyzer import analyze_banks

from visualizer import (
    plot_banks_map,
    plot_clusters_map,
    plot_density_map,
    plot_cluster_counts,
    plot_nearest_distance_histogram
)


def save_summary(stats, cluster_counts, output_path):
    with open(output_path, "w", encoding="utf-8") as file:
        file.write("Результати GIS-аналізу банківських установ\n")
        file.write("=" * 50 + "\n\n")

        file.write(f"Кількість банківських установ: {stats['total_banks']}\n")
        file.write(
            f"Середня відстань до найближчого банку: "
            f"{stats['avg_nearest_distance_km']} км\n"
        )
        file.write(
            f"Мінімальна відстань до найближчого банку: "
            f"{stats['min_nearest_distance_km']} км\n"
        )
        file.write(
            f"Максимальна відстань до найближчого банку: "
            f"{stats['max_nearest_distance_km']} км\n"
        )
        file.write(f"Кількість кластерів: {stats['clusters_count']}\n")
        file.write(f"Система координат для аналізу: {stats['analysis_crs']}\n\n")

        file.write("Кількість банків у кожному кластері:\n")
        file.write(cluster_counts.to_string(index=False))

    print(f"Текстовий звіт збережено: {output_path}")


def main():
    data_dir = Path(DATA_DIR)
    output_dir = Path(OUTPUT_DIR)

    data_dir.mkdir(parents=True, exist_ok=True)
    output_dir.mkdir(parents=True, exist_ok=True)

    raw_data_path = data_dir / "banks_kyiv_raw.geojson"
    prepared_data_path = data_dir / "banks_kyiv_points.geojson"
    prepared_csv_path = data_dir / "banks_kyiv_table.csv"

    banks_map_path = output_dir / "banks_map.png"
    clusters_map_path = output_dir / "banks_clusters_map.png"
    density_map_path = output_dir / "banks_density_map.png"

    cluster_counts_chart_path = output_dir / "cluster_counts_chart.png"
    nearest_distance_histogram_path = output_dir / "nearest_distance_histogram.png"

    analysis_csv_path = output_dir / "banks_analysis.csv"
    cluster_counts_path = output_dir / "cluster_counts.csv"
    summary_path = output_dir / "summary.txt"

    raw_banks = load_banks_from_osm(
        region_name=REGION_NAME,
        tags=BANK_TAGS,
        cache_path=raw_data_path
    )

    banks_points = prepare_bank_points(raw_banks)

    banks_points.to_file(prepared_data_path, driver="GeoJSON")

    banks_points.drop(columns="geometry").to_csv(
        prepared_csv_path,
        index=False,
        encoding="utf-8-sig"
    )

    print(f"Підготовлені GIS-дані збережено: {prepared_data_path}")
    print(f"Табличні дані збережено: {prepared_csv_path}")

    banks_projected = project_for_analysis(banks_points)

    stats, clustered_banks, cluster_centers, cluster_counts = analyze_banks(
        banks_projected=banks_projected,
        n_clusters=N_CLUSTERS
    )

    pd.DataFrame([stats]).to_csv(
        analysis_csv_path,
        index=False,
        encoding="utf-8-sig"
    )

    cluster_counts.to_csv(
        cluster_counts_path,
        index=False,
        encoding="utf-8-sig"
    )

    plot_banks_map(
        banks_gdf=banks_points,
        output_path=banks_map_path,
        web_crs=WEB_CRS
    )

    plot_clusters_map(
        clustered_banks=clustered_banks,
        cluster_centers=cluster_centers,
        output_path=clusters_map_path,
        web_crs=WEB_CRS
    )

    plot_density_map(
        banks_gdf=banks_points,
        output_path=density_map_path,
        web_crs=WEB_CRS
    )

    plot_cluster_counts(
        cluster_counts=cluster_counts,
        output_path=cluster_counts_chart_path
    )

    plot_nearest_distance_histogram(
        clustered_banks=clustered_banks,
        output_path=nearest_distance_histogram_path
    )

    save_summary(
        stats=stats,
        cluster_counts=cluster_counts,
        output_path=summary_path
    )

    print("\nГотово.")
    print("Основні результати:")
    print(stats)
    print("\nКількість банків у кластерах:")
    print(cluster_counts)


if __name__ == "__main__":
    main()