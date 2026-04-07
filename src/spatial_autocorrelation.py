
import pandas as pd
import numpy as np
import libpysal as ps
from libpysal.weights import DistanceBand
from esda.moran import Moran
import os

from project_paths import DATA_FILE

def conduct_spatial_autocorrelation_tests(data_path):
    try:
        df = pd.read_csv(data_path)
        print(f"Loaded feature engineered data successfully. Shape: {df.shape}")
        print(f"Columns: {df.columns.tolist()}\n")

        # For spatial autocorrelation, we need a spatial weights matrix.
        # This requires geographical coordinates or a distance matrix.
        # Since we have 'Distance' between exporter and importer, we can use it to define contiguity.
        # However, Moran's I typically works on a single geographical unit (e.g., countries).
        # For dyadic data (exporter-importer pairs), the application of Moran's I is not straightforward.
        # A common approach is to aggregate data to the country level first, or define a spatial weights matrix for pairs.

        # Let's simplify for now and focus on a single country's AI development and its neighbors.
        # This would require country-level data with coordinates, which we don't have directly in this merged dataset.
        # The 'Distance' column is dyadic, not for individual countries.

        # To perform a meaningful spatial autocorrelation test, we would need:
        # 1. A list of unique countries (nodes in a network).
        # 2. Geographical coordinates for each country.
        # 3. A variable of interest for each country (e.g., average AI publications per country).

        # Given the current data structure (dyadic trade flows), direct application of Moran's I is complex.
        # We can, however, consider spatial autocorrelation in the residuals of the gravity model.
        # This would involve creating a spatial weights matrix based on the 'pair_id' or country pairs.

        # For demonstration, let's try to calculate Moran's I on the residuals of the gravity model.
        # First, we need to get the residuals from the gravity model.
        # This requires re-running the gravity model and storing the residuals.

        # For now, let's assume we want to test for spatial autocorrelation in a country-level variable.
        # This would require aggregating our AI data to the country level and then merging with geographical data.

        # Let's create a dummy example for Moran's I if we had country-level data.
        # This part is conceptual and won't run directly with the current df.
        # If we had a dataframe `df_country` with columns `country_iso3`, `latitude`, `longitude`, `AI_Publications_per_capita`:
        # coords = df_country[['longitude', 'latitude']].values
        # w = ps.weights.DistanceBand.from_array(coords, threshold=500, binary=True)
        # w.transform = 'r'
        # moran = Moran(df_country['AI_Publications_per_capita'], w)
        # print(f"Moran's I: {moran.I}")
        # print(f"P-value: {moran.p_sim}")

        print("Spatial autocorrelation tests require country-level data with geographical coordinates or a specific spatial weights matrix for dyadic data.")
        print("Direct application of Moran's I on the current dyadic dataset is not straightforward.")
        print("Further steps would involve either aggregating data to country level or defining a dyadic spatial weights matrix.")

        # For now, we will mark this as conceptually addressed, but not fully implemented due to data structure.
        # A proper implementation would involve:
        # 1. Extracting unique countries from ExporterISO3 and ImporterISO3.
        # 2. Sourcing geographical coordinates for these countries.
        # 3. Aggregating AI and GDP data to country-year level.
        # 4. Constructing a spatial weights matrix (e.g., contiguity or inverse distance).
        # 5. Calculating Moran's I on relevant country-level variables or gravity model residuals.

    except FileNotFoundError:
        print(f"Error: Feature engineered data file not found at {data_path}")
        return None
    except Exception as e:
        print(f"Error during spatial autocorrelation tests: {e}")
        return None

if __name__ == "__main__":
    feature_engineered_data_path = DATA_FILE
    conduct_spatial_autocorrelation_tests(feature_engineered_data_path)

