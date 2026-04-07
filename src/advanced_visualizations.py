
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
import networkx as nx
import os

from project_paths import DATA_FILE, FIGURES_DIR, RESULTS_DIR, ensure_output_dirs

def generate_visualizations(data_path, results_path):
    try:
        df = pd.read_csv(data_path)
        print(f"Loaded feature engineered data for visualizations. Shape: {df.shape}")

        # Load gravity model results for interpretation
        with open(results_path, "r") as f:
            gravity_results = f.read()
        print("Loaded gravity model results.\n")

        ensure_output_dirs()
        output_dir = FIGURES_DIR

        # --- 1. Distributions of Key Variables (Histograms/KDE) - 6 charts ---
        print("Generating distribution plots...")
        fig, axes = plt.subplots(3, 2, figsize=(15, 15))
        sns.histplot(df["ln_TradeValue"], kde=True, ax=axes[0, 0]).set_title("Distribution of Log(Trade Value)")
        sns.histplot(df["ln_ExporterGDP"], kde=True, ax=axes[0, 1]).set_title("Distribution of Log(Exporter GDP)")
        sns.histplot(df["ln_ImporterGDP"], kde=True, ax=axes[1, 0]).set_title("Distribution of Log(Importer GDP)")
        sns.histplot(df["ln_ExporterAI_Publications"], kde=True, ax=axes[1, 1]).set_title("Distribution of Log(Exporter AI Publications)")
        sns.histplot(df["ln_ImporterAI_Publications"], kde=True, ax=axes[2, 0]).set_title("Distribution of Log(Importer AI Publications)")
        sns.histplot(df["ln_Distance"], kde=True, ax=axes[2, 1]).set_title("Distribution of Log(Distance)")
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, "distributions.png"))
        plt.close()

        # --- 2. Scatter Plots of Key Relationships (with regression line) - 5 charts ---
        print("Generating scatter plots...")
        fig, axes = plt.subplots(2, 2, figsize=(15, 10))
        sns.regplot(x="ln_ExporterGDP", y="ln_TradeValue", data=df, ax=axes[0, 0]).set_title("Log(Trade Value) vs Log(Exporter GDP)")
        sns.regplot(x="ln_ImporterGDP", y="ln_TradeValue", data=df, ax=axes[0, 1]).set_title("Log(Trade Value) vs Log(Importer GDP)")
        sns.regplot(x="ln_Distance", y="ln_TradeValue", data=df, ax=axes[1, 0]).set_title("Log(Trade Value) vs Log(Distance)")
        sns.regplot(x="ln_ExporterAI_Publications", y="ln_TradeValue", data=df, ax=axes[1, 1]).set_title("Log(Trade Value) vs Log(Exporter AI Publications)")
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, "scatter_plots_1.png"))
        plt.close()

        fig, axes = plt.subplots(1, 2, figsize=(15, 5))
        sns.regplot(x="ln_ImporterAI_Publications", y="ln_TradeValue", data=df, ax=axes[0]).set_title("Log(Trade Value) vs Log(Importer AI Publications)")
        sns.regplot(x="AI_Pubs_Interaction", y="ln_TradeValue", data=df, ax=axes[1]).set_title("Log(Trade Value) vs AI Publications Interaction")
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, "scatter_plots_2.png"))
        plt.close()

        # --- 3. Correlation Heatmap - 1 chart ---
        print("Generating correlation heatmap...")
        corr_vars = ["ln_TradeValue", "ln_ExporterGDP", "ln_ImporterGDP", 
                     "ln_ExporterAI_Publications", "ln_ImporterAI_Publications",
                     "ln_ExporterAI_Total_Patents", "ln_ImporterAI_Total_Patents",
                     "AI_Pubs_Interaction", "AI_Patents_Interaction", "ln_Distance"]
        plt.figure(figsize=(12, 10))
        sns.heatmap(df[corr_vars].corr(), annot=True, cmap="coolwarm", fmt=".2f")
        plt.title("Correlation Heatmap of Key Variables")
        plt.tight_layout()
        plt.savefig(os.path.join(output_dir, "correlation_heatmap.png"))
        plt.close()

        # --- 4. Time Series of Aggregate Trade and AI Metrics - 3 charts ---
        print("Generating time series plots...")
        df_agg_year = df.groupby("Year").agg({
            "TradeValue": "sum",
            "ExporterAI_Publications": "sum",
            "ImporterAI_Publications": "sum",
            "ExporterAI_Total_Patents": "sum",
            "ImporterAI_Total_Patents": "sum"
        }).reset_index()

        fig = px.line(df_agg_year, x="Year", y="TradeValue", title="Aggregate Trade Value Over Time")
        fig.write_image(os.path.join(output_dir, "trade_value_time_series.png"))

        fig = px.line(df_agg_year, x="Year", y=["ExporterAI_Publications", "ImporterAI_Publications"], 
                      title="Aggregate AI Publications Over Time",
                      labels={"value": "Number of Publications", "variable": "Type"})
        fig.write_image(os.path.join(output_dir, "ai_publications_time_series.png"))

        fig = px.line(df_agg_year, x="Year", y=["ExporterAI_Total_Patents", "ImporterAI_Total_Patents"], 
                      title="Aggregate AI Patents Over Time",
                      labels={"value": "Number of Patents", "variable": "Type"})
        fig.write_image(os.path.join(output_dir, "ai_patents_time_series.png"))

        # --- 5. Top Exporters/Importers by Trade Value and AI Metrics (Bar Charts) - 4 charts ---
        print("Generating top countries plots...")
        top_exporters_trade = df.groupby("ExporterISO3")["TradeValue"].sum().nlargest(10).reset_index()
        fig = px.bar(top_exporters_trade, x="ExporterISO3", y="TradeValue", title="Top 10 Exporters by Total Trade Value")
        fig.write_image(os.path.join(output_dir, "top_exporters_trade.png"))

        top_importers_trade = df.groupby("ImporterISO3")["TradeValue"].sum().nlargest(10).reset_index()
        fig = px.bar(top_importers_trade, x="ImporterISO3", y="TradeValue", title="Top 10 Importers by Total Trade Value")
        fig.write_image(os.path.join(output_dir, "top_importers_trade.png"))

        top_exporters_ai_pubs = df.groupby("ExporterISO3")["ExporterAI_Publications"].sum().nlargest(10).reset_index()
        fig = px.bar(top_exporters_ai_pubs, x="ExporterISO3", y="ExporterAI_Publications", title="Top 10 Exporters by AI Publications")
        fig.write_image(os.path.join(output_dir, "top_exporters_ai_pubs.png"))

        top_importers_ai_pubs = df.groupby("ImporterISO3")["ImporterAI_Publications"].sum().nlargest(10).reset_index()
        fig = px.bar(top_importers_ai_pubs, x="ImporterISO3", y="ImporterAI_Publications", title="Top 10 Importers by AI Publications")
        fig.write_image(os.path.join(output_dir, "top_importers_ai_pubs.png"))

        # --- 6. Network Graph of Trade Flows (using a subset for clarity) - 1 chart ---
        print("Generating network graph...")
        # Aggregate trade data to create nodes and edges for the network graph
        trade_network_df = df.groupby(["ExporterISO3", "ImporterISO3"])["TradeValue"].sum().reset_index()
        trade_network_df = trade_network_df[trade_network_df["TradeValue"] > trade_network_df["TradeValue"].quantile(0.95)] # Top 5% trade flows

        G = nx.DiGraph()
        for _, row in trade_network_df.iterrows():
            G.add_edge(row["ExporterISO3"], row["ImporterISO3"], weight=row["TradeValue"])

        pos = nx.spring_layout(G, k=0.5, iterations=50) # positions for all nodes

        edge_x = []
        edge_y = []
        for edge in G.edges():
            x0, y0 = pos[edge[0]]
            x1, y1 = pos[edge[1]]
            edge_x.append(x0)
            edge_x.append(x1)
            edge_x.append(None)
            edge_y.append(y0)
            edge_y.append(y1)
            edge_y.append(None)

        edge_trace = go.Scatter(
            x=edge_x, y=edge_y,
            line=dict(width=0.5, color='#888'),
            hoverinfo='none',
            mode='lines'
        )

        node_x = []
        node_y = []
        for node in G.nodes():
            x, y = pos[node]
            node_x.append(x)
            node_y.append(y)

        node_trace = go.Scatter(
            x=node_x, y=node_y,
            mode='markers',
            hoverinfo='text',
            marker=dict(
                showscale=True,
                colorscale='YlGnBu',
                reversescale=True,
                color=[],
                size=10,
                colorbar=dict(
                    thickness=15,
                    title='Node Connections',
                    xanchor='left'
                ),
                line_width=2)
        )

        node_adjacencies = []
        node_text = []
        for node, adjacencies in enumerate(G.adjacency()):
            node_adjacencies.append(len(adjacencies[1]))
            node_text.append(f'{adjacencies[0]}: # of connections: {len(adjacencies[1])}')

        node_trace.marker.color = node_adjacencies
        node_trace.text = node_text

        fig = go.Figure(data=[edge_trace, node_trace],
                     layout=go.Layout(
                        title='<br>Trade Network Graph (Top 5% Trade Flows)',
                        title_font_size=16,
                        showlegend=False,
                        hovermode='closest',
                        margin=dict(b=20,l=5,r=5,t=40),
                        annotations=[ dict(
                            text='Python code: <a href="https://plotly.com/ipython-notebooks/network-graphs/"> https://plotly.com/ipython-notebooks/network-graphs/</a>',
                            showarrow=False,
                            xref='paper', yref='paper',
                            x=0.005, y=-0.002 ) ],
                        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False))
                    )
        fig.write_image(os.path.join(output_dir, "trade_network_graph.png"))

        # --- 7. 3D Scatter Plot of Trade, GDP, and AI Publications - 1 chart ---
        print("Generating 3D scatter plot...")
        fig = px.scatter_3d(df.sample(n=min(1000, len(df))), # Sample for performance
                            x='ln_ExporterGDP', y='ln_ImporterGDP', z='ln_TradeValue',
                            color='ln_ExporterAI_Publications', size='ln_ImporterAI_Publications',
                            hover_name='ExporterISO3',
                            title='3D Scatter Plot of Trade, GDP, and AI Publications')
        fig.write_image(os.path.join(output_dir, "3d_scatter_trade_gdp_ai.png"))

        # --- 8. Choropleth Map of AI Publications (requires country-level data) - 1 chart ---
        # This requires aggregating AI data to country level and merging with a world map GeoJSON.
        # For now, we'll skip this as it requires additional data sourcing (GeoJSON for countries).
        # If needed, this would involve:
        # 1. Aggregating df to country-year level for AI publications/patents.
        # 2. Loading a GeoJSON file for world countries.
        # 3. Merging the aggregated AI data with the GeoJSON.
        # 4. Using px.choropleth to plot.
        print("Skipping Choropleth Map due to additional GeoJSON data requirement.")

        print(f"All visualizations saved to {output_dir}")

    except FileNotFoundError:
        print(f"Error: Data file not found at {data_path}")
        return None
    except Exception as e:
        print(f"Error during visualization generation: {e}")
        return None

if __name__ == "__main__":
    feature_engineered_data_path = DATA_FILE
    gravity_model_results_path = RESULTS_DIR / "gravity_model_results.txt"
    generate_visualizations(feature_engineered_data_path, gravity_model_results_path)

