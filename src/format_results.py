
import re

from project_paths import RESULTS_DIR, ensure_output_dirs

def format_gravity_results_to_markdown(results_path):
    with open(results_path, 'r', encoding="utf-8") as f:
        results_text = f.read()

    # Find the start and end of the parameter estimates section
    start_marker = "Parameter Estimates"
    end_marker = "F-test for Poolability"

    start_index = results_text.find(start_marker)
    end_index = results_text.find(end_marker)

    if start_index == -1 or end_index == -1:
        return "Could not find the parameter estimates table in the results file."

    # Adjust start_index to get to the actual table content after the header line
    # Find the line with 'Parameter  Std. Err.' and start from the next line
    table_header_line_match = re.search(r'Parameter\s+Std\.\s+Err\.\s+T-stat\s+P-value\s+Lower CI\s+Upper CI', results_text[start_index:end_index])
    if not table_header_line_match:
        return "Could not find table header line in the results file."

    # The actual table content starts after the header line and the separator line
    table_content_start = start_index + table_header_line_match.end() + results_text[start_index + table_header_line_match.end():end_index].find('\n') + 1
    table_content_end = results_text[table_content_start:end_index].rfind('=======') # Find the last separator before F-test
    if table_content_end == -1:
        table_content_end = end_index - table_content_start # If no separator, go to end_index

    table_raw_lines = results_text[table_content_start : table_content_start + table_content_end].strip().split('\n')

    # Create the Markdown table header
    markdown_table = "| Variable                      | Coefficient | Std. Err. | t-statistic | P>|t|   | [0.025 | 0.975] |\n"
    markdown_table += "|-------------------------------|-------------|-----------|-------------|---------|-------|---------|---------|\n"

    # Process each line of the parameter estimates
    for line in table_raw_lines:
        line = line.strip()
        if not line or line.startswith("-") or line.startswith("=") or line.startswith("const"): # Skip separators and const for now, will handle const later
            continue

        # Regex to capture variable name (can have spaces) and then the numeric values
        # The variable name can be multiple words, so capture everything until the first number
        match = re.match(r'([a-zA-Z_.]+)\s+([-+]?\d+\.\d+)\s+(\d+\.\d+)\s+([-+]?\d+\.\d+)\s+(\d+\.\d+)\s+([-+]?\d+\.\d+)\s+([-+]?\d+\.\d+)', line)
        if match:
            variable, coefficient, std_err, t_stat, p_value, conf_int_lower, conf_int_upper = match.groups()

            # Format the p-value with significance stars
            p_value_float = float(p_value)
            if p_value_float < 0.01:
                p_value_str = f"{p_value}***"
            elif p_value_float < 0.05:
                p_value_str = f"{p_value}**"
            elif p_value_float < 0.1:
                p_value_str = f"{p_value}*"
            else:
                p_value_str = p_value

            markdown_table += f"| {variable:<29} | {coefficient:<11} | {std_err:<9} | {t_stat:<11} | {p_value_str:<7} | {conf_int_lower:<7} | {conf_int_upper:<7} |\n"
        else:
            print(f"Warning: Could not parse line: {line}")

    # Handle the 'const' line separately as it might have different spacing
    const_line_match = re.search(r'const\s+([-+]?\d+\.\d+)\s+(\d+\.\d+)\s+([-+]?\d+\.\d+)\s+(\d+\.\d+)\s+([-+]?\d+\.\d+)\s+([-+]?\d+\.\d+)', results_text[table_content_start : table_content_start + table_content_end])
    if const_line_match:
        coefficient, std_err, t_stat, p_value, conf_int_lower, conf_int_upper = const_line_match.groups()
        p_value_float = float(p_value)
        if p_value_float < 0.01:
            p_value_str = f"{p_value}***"
        elif p_value_float < 0.05:
            p_value_str = f"{p_value}**"
        elif p_value_float < 0.1:
            p_value_str = f"{p_value}*"
        else:
            p_value_str = p_value
        markdown_table += f"| {'const':<29} | {coefficient:<11} | {std_err:<9} | {t_stat:<11} | {p_value_str:<7} | {conf_int_lower:<7} | {conf_int_upper:<7} |\n"


    # Add summary statistics
    summary_stats = {
        "R-squared": re.search(r"R-squared:\s+([\d.]+)", results_text).group(1),
        "No. Observations": re.search(r"No. Observations:\s+([\d]+)", results_text).group(1),
        "Entities": re.search(r"Entities:\s+([\d]+)", results_text).group(1),
        "Time periods": re.search(r"Time periods:\s+([\d]+)", results_text).group(1),
    }

    markdown_table += "\n**Summary Statistics:**\n\n"
    markdown_table += f"- **R-squared:** {summary_stats['R-squared']}\n"
    markdown_table += f"- **Number of Observations:** {summary_stats['No. Observations']}\n"
    markdown_table += f"- **Number of Entities (Country Pairs):** {summary_stats['Entities']}\n"
    markdown_table += f"- **Time Periods:** {summary_stats['Time periods']}\n"
    markdown_table += "- **Effects:** Entity and Time Fixed Effects\n"
    markdown_table += "- **Significance Levels:** *** p<0.01, ** p<0.05, * p<0.1\n"

    return markdown_table

if __name__ == "__main__":
    ensure_output_dirs()
    results_path = RESULTS_DIR / "gravity_model_results.txt"
    output_path = RESULTS_DIR / "formatted_regression_table.md"
    formatted_table = format_gravity_results_to_markdown(results_path)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(formatted_table)
    print(f"Formatted regression table saved to {output_path}")

