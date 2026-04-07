
import pandas as pd
import numpy as np
import statsmodels.api as sm
from linearmodels import PanelOLS, PooledOLS, RandomEffects

from project_paths import DATA_FILE, RESULTS_DIR, ensure_output_dirs

def run_robustness_checks(data_path):
    results_output = []

    try:
        df = pd.read_csv(data_path)
        df.dropna(inplace=True)
        df["pair_id"] = df["ExporterISO3"] + "-" + df["ImporterISO3"]
        df = df.set_index(["pair_id", "Year"])

        exog_vars = [
            "ln_ExporterGDP",
            "ln_ImporterGDP",
            "ln_ExporterAI_Publications",
            "ln_ImporterAI_Publications",
            "ln_ExporterAI_Total_Patents",
            "ln_ImporterAI_Total_Patents",
            "AI_Pubs_Interaction",
            "AI_Patents_Interaction"
        ]
        exog = sm.add_constant(df[exog_vars])
        endog = df["ln_TradeValue"]

        # --- Robustness Check 1: Pooled OLS (without fixed effects) ---
        results_output.append("\n--- Robustness Check 1: Pooled OLS ---\n")
        mod_pooled = PooledOLS(endog, exog)
        pooled_res = mod_pooled.fit()
        results_output.append(str(pooled_res))

        # --- Robustness Check 2: Random Effects Model ---
        results_output.append("\n--- Robustness Check 2: Random Effects Model ---\n")
        mod_re = RandomEffects(endog, exog)
        re_res = mod_re.fit()
        results_output.append(str(re_res))

        # --- Robustness Check 3: Fixed Effects without Time Effects ---
        results_output.append("\n--- Robustness Check 3: Fixed Effects without Time Effects ---\n")
        mod_fe_no_time = PanelOLS(endog, exog, entity_effects=True, drop_absorbed=True)
        fe_no_time_res = mod_fe_no_time.fit()
        results_output.append(str(fe_no_time_res))

    except FileNotFoundError:
        results_output.append(f"Error: Feature engineered data file not found at {data_path}")
    except Exception as e:
        results_output.append(f"Error during robustness checks: {e}")

    return "\n".join(results_output)

if __name__ == "__main__":
    ensure_output_dirs()
    feature_engineered_data_path = DATA_FILE
    robustness_results = run_robustness_checks(feature_engineered_data_path)
    results_file = RESULTS_DIR / "robustness_check_results.txt"
    with open(results_file, "w", encoding="utf-8") as f:
        f.write(robustness_results)
    print(f"Robustness check results saved to {results_file}")

