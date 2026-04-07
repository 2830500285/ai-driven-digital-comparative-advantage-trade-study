
import pandas as pd
import numpy as np
import statsmodels.api as sm
from linearmodels import PanelOLS
from linearmodels.panel import PanelOLS, RandomEffects

from project_paths import DATA_FILE, RESULTS_DIR, ensure_output_dirs

def build_and_run_gravity_model(data_path):
    try:
        df = pd.read_csv(data_path)
        print(f"Loaded feature engineered data successfully. Shape: {df.shape}")
        print(f"Columns: {df.columns.tolist()}\n")

        # Drop rows with NaN values that might have been introduced during log transformation or intensity calculation
        df.dropna(inplace=True)
        print(f"Shape after dropping NaNs for model: {df.shape}")

        # Create a MultiIndex for panel data (Entity, Time)
        # Here, Entity is the pair of ExporterISO3 and ImporterISO3
        df["pair_id"] = df["ExporterISO3"] + "-" + df["ImporterISO3"]
        df = df.set_index(["pair_id", "Year"])

        # Define exogenous variables (independent variables)
        exog_vars = [
            "ln_ExporterGDP",
            "ln_ImporterGDP",
            "ln_Distance", # Distance is time-invariant for a pair, will be absorbed by entity_effects
            "ln_ExporterAI_Publications",
            "ln_ImporterAI_Publications",
            "ln_ExporterAI_Total_Patents",
            "ln_ImporterAI_Total_Patents",
            # Add interaction terms
            "AI_Pubs_Interaction",
            "AI_Patents_Interaction"
        ]
        exog = sm.add_constant(df[exog_vars])

        # Define endogenous variable (dependent variable)
        endog = df["ln_TradeValue"]

        # Run Panel OLS (Fixed Effects model is common for gravity models)
        # Set drop_absorbed=True to automatically handle variables absorbed by fixed effects
        mod = PanelOLS(endog, exog, entity_effects=True, time_effects=True, drop_absorbed=True)
        fe_res = mod.fit()
        print("\nFixed Effects Model Results:")
        print(fe_res)

        # Optionally, run Random Effects model
        # mod_re = RandomEffects(endog, exog)
        # re_res = mod_re.fit()
        # print("\nRandom Effects Model Results:")
        # print(re_res)

        return fe_res

    except FileNotFoundError:
        print(f"Error: Feature engineered data file not found at {data_path}")
        return None
    except Exception as e:
        print(f"Error during gravity model construction: {e}")
        return None

if __name__ == "__main__":
    ensure_output_dirs()
    feature_engineered_data_path = DATA_FILE
    gravity_model_results = build_and_run_gravity_model(feature_engineered_data_path)
    if gravity_model_results is not None:
        print("Gravity model successfully constructed and run.")
        results_file = RESULTS_DIR / "gravity_model_results.txt"
        with open(results_file, "w", encoding="utf-8") as f:
            f.write(str(gravity_model_results))
        print(f"Gravity model results saved to {results_file}")
    else:
        print("Failed to construct and run gravity model.")

