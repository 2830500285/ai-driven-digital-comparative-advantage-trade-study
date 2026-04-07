import os

import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import seaborn as sns

from project_paths import DATA_FILE, FIGURES_DIR, ensure_output_dirs


def generate_additional_visualizations(data_path):
    try:
        df = pd.read_csv(data_path)
        print(f"Loaded feature engineered data for additional visualizations. Shape: {df.shape}")

        ensure_output_dirs()
        output_dir = FIGURES_DIR

        print("Generating box plot of trade value by year...")
        fig = px.box(df, x="Year", y="ln_TradeValue", title="Distribution of Log(Trade Value) by Year")
        fig.write_image(os.path.join(output_dir, "box_plot_trade_value_by_year.png"))

        print("Generating heatmap of AI publications by country and year...")
        ai_pubs_pivot = df.groupby(["Year", "ExporterISO3"])["ExporterAI_Publications"].sum().unstack().fillna(0)
        plt.figure(figsize=(16, 10))
        ax = sns.heatmap(ai_pubs_pivot.loc[:, (ai_pubs_pivot != 0).any(axis=0)], cmap="viridis")
        ax.collections[0].colorbar.set_label("AI Publications")
        plt.title("Heatmap of AI Publications by Country and Year")
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, "heatmap_ai_publications_country_year.png"))
        plt.close()

        print("Generating treemap of total trade value...")
        trade_agg = df.groupby(["ExporterISO3", "ImporterISO3"])["TradeValue"].sum().reset_index()
        trade_agg = trade_agg.nlargest(50, "TradeValue")
        fig = px.treemap(
            trade_agg,
            path=[px.Constant("World Trade"), "ExporterISO3", "ImporterISO3"],
            values="TradeValue",
            title="Treemap of Top Bilateral Trade Flows",
        )
        fig.write_image(os.path.join(output_dir, "treemap_trade_flows.png"))

        print("Generating sunburst chart of AI patents...")
        patents_agg = df.groupby(["Year", "ExporterISO3"])["ExporterAI_Total_Patents"].sum().reset_index()
        patents_agg = patents_agg[patents_agg["ExporterAI_Total_Patents"] > 0]
        patents_agg = patents_agg.nlargest(50, "ExporterAI_Total_Patents")
        fig = px.sunburst(
            patents_agg,
            path=["Year", "ExporterISO3"],
            values="ExporterAI_Total_Patents",
            title="Sunburst Chart of Top AI Patents by Exporter and Year",
        )
        fig.write_image(os.path.join(output_dir, "sunburst_ai_patents.png"))

        print("Generating line chart of average AI publications...")
        avg_ai_pubs = df.groupby(["Year", "ExporterISO3"])["ExporterAI_Publications"].mean().reset_index()
        top_countries = avg_ai_pubs.groupby("ExporterISO3")["ExporterAI_Publications"].mean().nlargest(10).index
        avg_ai_pubs_filtered = avg_ai_pubs[avg_ai_pubs["ExporterISO3"].isin(top_countries)]
        fig = px.line(
            avg_ai_pubs_filtered,
            x="Year",
            y="ExporterAI_Publications",
            color="ExporterISO3",
            title="Average AI Publications Over Time for Top 10 Countries",
        )
        fig.write_image(os.path.join(output_dir, "line_chart_avg_ai_pubs.png"))

        print("Generating scatter plot matrix...")
        splom_vars = ["ln_TradeValue", "ln_ExporterGDP", "ln_ImporterGDP", "ln_Distance", "ln_ExporterAI_Publications"]
        fig = px.scatter_matrix(df.sample(n=min(1000, len(df))), dimensions=splom_vars, title="Scatter Plot Matrix of Key Variables")
        fig.write_image(os.path.join(output_dir, "scatter_plot_matrix.png"))

        print("Generating violin plot of trade value by year...")
        fig = px.violin(
            df,
            x="Year",
            y="ln_TradeValue",
            box=True,
            points="all",
            title="Violin Plot of Log(Trade Value) by Year",
        )
        fig.write_image(os.path.join(output_dir, "violin_plot_trade_value_by_year.png"))

        print("Generating area chart of total AI publications...")
        total_ai_pubs_year = df.groupby("Year")["ExporterAI_Publications"].sum().reset_index()
        fig = px.area(total_ai_pubs_year, x="Year", y="ExporterAI_Publications", title="Total AI Publications by Year")
        fig.write_image(os.path.join(output_dir, "area_chart_total_ai_pubs.png"))

        print("Generating bubble chart...")
        fig = px.scatter(
            df.sample(n=min(1000, len(df))),
            x="ln_ExporterGDP",
            y="ln_ExporterAI_Publications",
            size="ln_TradeValue",
            color="Year",
            hover_name="ExporterISO3",
            log_x=True,
            size_max=60,
            title="Exporter GDP vs AI Publications (Bubble Chart)",
        )
        fig.write_image(os.path.join(output_dir, "bubble_chart_gdp_ai_trade.png"))

        print("Generating density heatmap...")
        fig = px.density_heatmap(
            df.sample(n=min(1000, len(df))),
            x="ln_ExporterGDP",
            y="ln_ImporterGDP",
            title="Density Heatmap of Exporter vs Importer GDP",
        )
        fig.write_image(os.path.join(output_dir, "density_heatmap_gdp.png"))

        print("Generating parallel coordinates plot...")
        parallel_vars = [
            "ln_TradeValue",
            "ln_ExporterGDP",
            "ln_ImporterGDP",
            "ln_Distance",
            "ln_ExporterAI_Publications",
            "ln_ImporterAI_Publications",
        ]
        fig = px.parallel_coordinates(
            df.sample(n=min(1000, len(df))),
            dimensions=parallel_vars,
            title="Parallel Coordinates Plot of Key Variables",
        )
        fig.write_image(os.path.join(output_dir, "parallel_coordinates_plot.png"))

        print("Skipping Choropleth Map due to additional GeoJSON data requirement.")
        print(f"All additional visualizations saved to {output_dir}")

    except FileNotFoundError:
        print(f"Error: Data file not found at {data_path}")
        return None
    except Exception as e:
        print(f"Error during visualization generation: {e}")
        return None


if __name__ == "__main__":
    generate_additional_visualizations(DATA_FILE)
