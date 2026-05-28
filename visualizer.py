import matplotlib.pyplot as plt
import contextily as ctx


def add_basemap_safely(ax):
    try:
        ctx.add_basemap(ax)
    except Exception as error:
        print("Не вдалося додати картографічну підкладку.")
        print(error)


def plot_banks_map(banks_gdf, output_path, web_crs):
    banks_web = banks_gdf.to_crs(web_crs)

    fig, ax = plt.subplots(figsize=(10, 10))

    banks_web.plot(
        ax=ax,
        markersize=35,
        alpha=0.8
    )

    add_basemap_safely(ax)

    ax.set_title(
        "Геопросторове розміщення банківських установ",
        fontsize=14
    )

    ax.set_axis_off()

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"Карту банків збережено: {output_path}")


def plot_clusters_map(clustered_banks, cluster_centers, output_path, web_crs):
    banks_web = clustered_banks.to_crs(web_crs)
    centers_web = cluster_centers.to_crs(web_crs)

    fig, ax = plt.subplots(figsize=(10, 10))

    banks_web["cluster_label"] = banks_web["cluster"].apply(
        lambda value: f"Кластер {value}"
    )

    banks_web.plot(
        ax=ax,
        column="cluster_label",
        categorical=True,
        legend=True,
        markersize=35,
        alpha=0.8,
        legend_kwds={
            "title": "Просторові кластери"
        }
    )

    centers_web.plot(
        ax=ax,
        marker="X",
        markersize=180
    )

    add_basemap_safely(ax)

    ax.set_title(
        "Кластеризація банківських установ за географічним розміщенням",
        fontsize=14
    )

    ax.set_axis_off()

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"Карту кластерів збережено: {output_path}")


def plot_density_map(banks_gdf, output_path, web_crs):
    banks_web = banks_gdf.to_crs(web_crs)

    fig, ax = plt.subplots(figsize=(10, 10))

    x = banks_web.geometry.x
    y = banks_web.geometry.y

    hexbin = ax.hexbin(
        x,
        y,
        gridsize=35,
        mincnt=1,
        alpha=0.75
    )

    add_basemap_safely(ax)

    colorbar = fig.colorbar(hexbin, ax=ax)
    colorbar.set_label("Кількість банківських установ у комірці")

    ax.set_title(
        "Щільність розміщення банківських установ",
        fontsize=14
    )

    ax.set_axis_off()

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"Карту щільності банків збережено: {output_path}")


def plot_cluster_counts(cluster_counts, output_path):
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.bar(
        cluster_counts["cluster"].astype(str),
        cluster_counts["banks_count"]
    )

    ax.set_title("Кількість банківських установ у кластерах")
    ax.set_xlabel("Номер кластера")
    ax.set_ylabel("Кількість банків")

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"Діаграму кластерів збережено: {output_path}")


def plot_nearest_distance_histogram(clustered_banks, output_path):
    fig, ax = plt.subplots(figsize=(8, 5))

    ax.hist(
        clustered_banks["nearest_distance_km"],
        bins=30
    )

    ax.set_title("Розподіл відстаней до найближчого банку")
    ax.set_xlabel("Відстань до найближчого банку, км")
    ax.set_ylabel("Кількість банківських установ")

    plt.tight_layout()
    plt.savefig(output_path, dpi=300)
    plt.close()

    print(f"Гістограму відстаней збережено: {output_path}")