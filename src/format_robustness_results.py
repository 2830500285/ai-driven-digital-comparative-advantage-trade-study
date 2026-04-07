
import re

from project_paths import RESULTS_DIR, ensure_output_dirs

def format_robustness_results_to_markdown(results_path):
    with open(results_path, 'r', encoding="utf-8") as f:
        results_text = f.read()

    output_markdown = []

    # Split the results into individual check sections
    check_sections_raw = re.split(r'\n(--- Robustness Check \d: .+? ---)\n', results_text)
    processed_sections = []
    # Re-combine title with its content
    i = 0
    while i < len(check_sections_raw):
        if check_sections_raw[i].startswith('--- Robustness Check'):
            if i + 1 < len(check_sections_raw):
                processed_sections.append(check_sections_raw[i] + '\n' + check_sections_raw[i+1])
                i += 2
            else:
                processed_sections.append(check_sections_raw[i])
                i += 1
        else:
            i += 1

    for i, section in enumerate(processed_sections):
        title_match = re.match(r'--- Robustness Check \d: (.+?) ---', section)
        title = title_match.group(1).strip() if title_match else f'Robustness Check {i+1}'
        output_markdown.append(f'\n### {title}\n')

        start_marker = "Parameter Estimates"
        end_marker = "F-test for Poolability"

        start_index = section.find(start_marker)
        end_index = section.find(end_marker)

        if start_index == -1:
            output_markdown.append("Could not find parameter estimates for this check.\n")
            continue

        table_header_line_match = re.search(r'Parameter\s+Std\.\s+Err\.\s+T-stat\s+P-value\s+Lower CI\s+Upper CI', section[start_index:])
        if not table_header_line_match:
            output_markdown.append("Could not find table header line for this check.\n")
            continue

        table_content_start_relative = start_index + table_header_line_match.end() + section[start_index + table_header_line_match.end():].find('\n') + 1

        if end_index != -1 and end_index > table_content_start_relative:
            table_raw_content = section[table_content_start_relative:end_index].strip()
        else:
            table_raw_content = section[table_content_start_relative:].strip()

        table_raw_lines = table_raw_content.split('\n')

        markdown_table = "| Variable                      | Coefficient | Std. Err. | t-statistic | P>|t|   | [0.025 | 0.975] |\n"
        markdown_table += "|-------------------------------|-------------|-----------|-------------|---------|-------|---------|---------|\n"

        # Process the 'const' line first if it exists and is not already processed
        const_line_match = re.search(r'const\s+([-+]?\d+\.\d+)\s+(\d+\.\d+)\s+([-+]?\d+\.\d+)\s+(\d+\.\d+)\s+([-+]?\d+\.\d+)\s+([-+]?\d+\.\d+)', table_raw_content)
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

        # Process other lines
        for line in table_raw_lines:
            line = line.strip()
            if not line or line.startswith("-") or line.startswith("=") or line.startswith("const"): # Skip const here to avoid duplication
                continue

            match = re.match(r'([a-zA-Z_.]+)\s+([-+]?\d+\.\d+)\s+(\d+\.\d+)\s+([-+]?\d+\.\d+)\s+(\d+\.\d+)\s+([-+]?\d+\.\d+)\s+([-+]?\d+\.\d+)', line)
            if match:
                variable, coefficient, std_err, t_stat, p_value, conf_int_lower, conf_int_upper = match.groups()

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

        output_markdown.append(markdown_table)

        summary_stats = {
            "R-squared": re.search(r"R-squared:\s+([\d.]+)", section).group(1) if re.search(r"R-squared:\s+([\d.]+)", section) else "N/A",
            "No. Observations": re.search(r"No. Observations:\s+([\d]+)", section).group(1) if re.search(r"No. Observations:\s+([\d]+)", section) else "N/A",
            "Entities": re.search(r"Entities:\s+([\d]+)", section).group(1) if re.search(r"Entities:\s+([\d]+)", section) else "N/A",
            "Time periods": re.search(r"Time periods:\s+([\d]+)", section).group(1) if re.search(r"Time periods:\s+([\d]+)", section) else "N/A",
        }

        output_markdown.append("\n**Summary Statistics:**\n\n")
        output_markdown.append(f"- **R-squared:** {summary_stats['R-squared']}\n")
        output_markdown.append(f"- **Number of Observations:** {summary_stats['No. Observations']}\n")
        output_markdown.append(f"- **Number of Entities (Country Pairs):** {summary_stats['Entities']}\n")
        output_markdown.append(f"- **Time Periods:** {summary_stats['Time periods']}\n")
        output_markdown.append("- **Significance Levels:** *** p<0.01, ** p<0.05, * p<0.1\n")

    return "\n".join(output_markdown)

if __name__ == "__main__":
    ensure_output_dirs()
    results_path = RESULTS_DIR / "robustness_check_results.txt"
    output_path = RESULTS_DIR / "formatted_robustness_tables.md"
    formatted_robustness_tables = format_robustness_results_to_markdown(results_path)
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(formatted_robustness_tables)
    print(f"Formatted robustness check tables saved to {output_path}")

