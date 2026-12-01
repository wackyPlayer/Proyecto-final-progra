"""
Final python project - data analyzer

Authored by Juan Pablo Guardado Baez, Leon Roberto Cervantes and Maximo Homero Soria Rocha

"""
import csv
import matplotlib.pyplot as plt

# Files
ACCIDENTS_FILE = "traffic_accidents_trimmed.csv"
TRAFFIC_FILE = "traffic_dataset_trimmed.csv"
REPORT_FILE = "traffic_report.txt"

# Row limits
MINIMUM_ROWS = 10
MAXIMUM_ROWS = 250000

# Accident columns
COL_CRASH_DATE = 0
COL_CONTROL_DEVICE = 1
COL_WEATHER = 2
COL_LIGHTING = 3
COL_CRASH_TYPE = 4
COL_ROAD_SURFACE = 6
COL_SEVERITY = 10
COL_ACCIDENT_PERIOD = 11

# Traffic columns
COL_VEHICLE_COUNT = 1
COL_AVERAGE_SPEED = 2
COL_TRAFFIC_PERIOD = 4

# Result matrix columns: [label, records, value]
RESULT_LABEL = 0
RESULT_RECORDS = 1
RESULT_VALUE = 2

# Time periods
TIME_PERIODS = ["morning", "afternoon", "evening", "night"]
MORNING_START = 6
AFTERNOON_START = 12
EVENING_START = 18

# Speed ranges
SPEED_RANGE_WIDTH = 10
TOP_SPEED = 120

# Analysis settings
MAX_CHART_CATEGORIES = 8
SMALL_DIFFERENCE = 5
NO_INJURY_LABEL = "NO INDICATION OF INJURY"

# Menu
EXIT_OPTION = 0
LAST_OPTION = 10
CROSS_TABLE_OPTION = 10

CATEGORY_OPTIONS = [
    [4, "Accidents by type of accident", COL_CRASH_TYPE],
    [5, "Accidents by lighting condition", COL_LIGHTING],
    [6, "Accidents by road surface condition", COL_ROAD_SURFACE],
    [7, "Accidents by traffic control device", COL_CONTROL_DEVICE],
    [8, "Accidents by weather condition", COL_WEATHER],
    [9, "Accidents by severity of injury", COL_SEVERITY],
]

# Chart settings
CHART_SIZE = (10, 6)
BAR_COLOR = "steelblue"

def read_csv_as_matrix(file_name, max_rows):
    headers = []
    matrix = []
    try:
        with open(file_name, "r", newline="", encoding="utf-8") as data_file:
            reader = csv.reader(data_file)
            headers = next(reader, [])
            row = next(reader, None)
            while row != None and len(matrix) < max_rows:
                matrix.append(row)
                row = next(reader, None)
    except FileNotFoundError:
        print(f"ERROR: the file {file_name} was not found.")
    return headers, matrix

def convert_text_to_number(text):
    try:
        value = int(text)
    except ValueError:
        try:
            value = float(text)
        except ValueError:
            value = text
    return value

def convert_numeric_values(matrix):
    new_matrix = []
    for row in matrix:
        new_row = []
        for value in row:
            new_row.append(convert_text_to_number(value))
        new_matrix.append(new_row)
    return new_matrix

def extract_hour(crash_date):
    hour = int(crash_date[11:13])
    if crash_date.endswith("AM") or crash_date.endswith("PM"):
        hour = hour % 12
        if crash_date.endswith("PM"):
            hour = hour + 12
    return hour

def hour_to_period(hour):
    if MORNING_START <= hour < AFTERNOON_START:
        period = "morning"
    elif AFTERNOON_START <= hour < EVENING_START:
        period = "afternoon"
    elif hour >= EVENING_START:
        period = "evening"
    else:
        period = "night"
    return period

def add_period_column(accident_matrix):
    for row in accident_matrix:
        hour = extract_hour(row[COL_CRASH_DATE])
        row.append(hour_to_period(hour))

def calculate_percentage(part, total):
    percentage = 0.0
    if total != 0:
        percentage = 100 * part / total
    return percentage

def calculate_average(total, records):
    average = 0.0
    if records != 0:
        average = total / records
    return average

def find_row_position(results, label):
    position = -1
    for index in range(len(results)):
        if results[index][RESULT_LABEL] == label:
            position = index
    return position

def count_categories(matrix, column, fixed_labels):
    results = []
    for label in fixed_labels:
        results.append([label, 0, 0.0])
    for row in matrix:
        label = row[column]
        position = find_row_position(results, label)
        if position == -1:
            results.append([label, 1, 0.0])
        else:
            results[position][RESULT_RECORDS] += 1
    for result in results:
        result[RESULT_VALUE] = calculate_percentage(result[RESULT_RECORDS], len(matrix))
    return results

def sort_results(results):
    ordered = []
    for row in results:
        ordered.append(row)
    for start in range(len(ordered)):
        highest = start
        for index in range(start + 1, len(ordered)):
            if ordered[index][RESULT_VALUE] > ordered[highest][RESULT_VALUE]:
                highest = index
        temporary = ordered[start]
        ordered[start] = ordered[highest]
        ordered[highest] = temporary
    return ordered

def group_small_categories(results, max_rows):
    grouped = results
    if len(results) > max_rows:
        grouped = []
        other_records = 0
        other_percentage = 0.0
        for index in range(len(results)):
            if index < max_rows - 1:
                grouped.append(results[index])
            else:
                other_records += results[index][RESULT_RECORDS]
                other_percentage += results[index][RESULT_VALUE]
        other_label = "ALL OTHERS (" + str(len(results) - max_rows + 1) + " types)"
        grouped.append([other_label, other_records, other_percentage])
    return grouped

def average_by_period(traffic_matrix, value_column):
    results = []
    for period in TIME_PERIODS:
        total = 0
        records = 0
        for row in traffic_matrix:
            if row[COL_TRAFFIC_PERIOD] == period:
                total += row[value_column]
                records += 1
        average = calculate_average(total, records)
        results.append([period, records, average])
    return results

def find_speed_range(speed, number_of_ranges):
    position = int(speed // SPEED_RANGE_WIDTH)
    if position >= number_of_ranges:
        position = number_of_ranges - 1
    if position < 0:
        position = 0
    return position

def average_by_speed_range(traffic_matrix, value_column):
    results = []
    totals = []
    for start in range(0, TOP_SPEED, SPEED_RANGE_WIDTH):
        label = str(start) + "-" + str(start + SPEED_RANGE_WIDTH)
        results.append([label, 0, 0.0])
        totals.append(0)
    for row in traffic_matrix:
        position = find_speed_range(row[COL_AVERAGE_SPEED], len(results))
        totals[position] += row[value_column]
        results[position][RESULT_RECORDS] += 1
    for position in range(len(results)):
        results[position][RESULT_VALUE] = calculate_average(totals[position], results[position][RESULT_RECORDS])
    return results

def find_highest(results):
    highest = results[0]
    for row in results:
        if row[RESULT_VALUE] > highest[RESULT_VALUE]:
            highest = row
    return highest

def find_lowest(results):
    lowest = find_highest(results)
    found = False
    for row in results:
        if row[RESULT_RECORDS] > 0:
            if found == False or row[RESULT_VALUE] < lowest[RESULT_VALUE]:
                lowest = row
                found = True
    return lowest

def get_unique_values(matrix, column):
    values = []
    for row in matrix:
        if row[column] not in values:
            values.append(row[column])
    return values

def build_cross_table(matrix, row_column, column_column):
    row_labels = get_unique_values(matrix, row_column)
    column_labels = get_unique_values(matrix, column_column)
    table = []
    for i in range(len(row_labels)):
        table_row = []
        for j in range(len(column_labels)):
            table_row.append(0)
        table.append(table_row)
    for row in matrix:
        row_position = row_labels.index(row[row_column])
        column_position = column_labels.index(row[column_column])
        table[row_position][column_position] += 1
    return row_labels, column_labels, table

def calculate_row_percentages(table):
    percentages = []
    for row in table:
        row_total = 0
        for count in row:
            row_total += count
        new_row = []
        for count in row:
            new_row.append(calculate_percentage(count, row_total))
        percentages.append(new_row)
    return percentages

def calculate_injury_rates(row_labels, column_labels, table):
    results = []
    for position in range(len(row_labels)):
        accidents = 0
        for count in table[position]:
            accidents += count
        without_injury = 0
        if NO_INJURY_LABEL in column_labels:
            column = column_labels.index(NO_INJURY_LABEL)
            without_injury = table[position][column]
        rate = calculate_percentage(accidents - without_injury, accidents)
        results.append([row_labels[position], accidents, rate])
    return results

def build_results_lines(title, headers, results, conclusion):
    lines = []
    lines.append("")
    lines.append("=" * 70)
    lines.append(title.upper())
    lines.append("=" * 70)
    line = headers[0]
    while len(line) < 40:
        line += " "
    rec = str(headers[1])
    while len(rec) < 12:
        rec = " " + rec
    val = str(headers[2])
    while len(val) < 16:
        val = " " + val
    lines.append(line + rec + val)
    lines.append("-" * 70)
    for row in results:
        label = str(row[RESULT_LABEL])
        while len(label) < 40:
            label += " "
        records = str(row[RESULT_RECORDS])
        while len(records) < 12:
            records = " " + records
        value = f"{row[RESULT_VALUE]:.2f}"
        while len(value) < 16:
            value = " " + value
        lines.append(label + records + value)
    lines.append("-" * 70)
    lines.append(conclusion)
    return lines

def build_cross_table_lines(row_labels, column_labels, percentages):
    lines = []
    lines.append("")
    lines.append("Percentage of accidents by injury severity (columns):")
    header = "Lighting condition"
    while len(header) < 26:
        header += " "
    for position in range(len(column_labels)):
        lines.append("  (" + str(position + 1) + ") " + str(column_labels[position]))
        col_name = "(" + str(position + 1) + ")"
        while len(col_name) < 8:
            col_name = " " + col_name
        header += col_name
    lines.append(header)
    for position in range(len(row_labels)):
        line = str(row_labels[position])
        while len(line) < 26:
            line += " "
        for percentage in percentages[position]:
            value = f"{percentage:.1f}"
            while len(value) < 8:
                value = " " + value
            line += value
        lines.append(line)
    return lines

def describe_highest_average(results, group_name):
    highest = find_highest(results)
    lowest = find_lowest(results)
    difference = calculate_percentage(highest[RESULT_VALUE] - lowest[RESULT_VALUE], highest[RESULT_VALUE])
    conclusion = "ANSWER: the " + group_name + " with the highest traffic is '" + str(highest[RESULT_LABEL]) + "', with " + f"{highest[RESULT_VALUE]:.2f}" + " vehicles on average."
    if difference < SMALL_DIFFERENCE:
        conclusion += "\nNOTE: the lowest group is only " + f"{difference:.1f}" + "% below it, so traffic is almost the same in all the groups."
    return conclusion

def describe_most_common(results, total):
    highest = find_highest(results)
    conclusion = "ANSWER: the group with the most accidents is '" + str(highest[RESULT_LABEL]) + "': " + str(highest[RESULT_RECORDS]) + " of " + str(total) + " accidents (" + f"{highest[RESULT_VALUE]:.1f}" + "%)."
    return conclusion

def start_report(accident_rows, traffic_rows):
    with open(REPORT_FILE, "w", encoding="utf-8") as report:
        report.write("TRAFFIC AND ACCIDENT ANALYSIS REPORT\n")
        report.write("Accident records analyzed: " + str(accident_rows) + "\n")
        report.write("Traffic records analyzed: " + str(traffic_rows) + "\n")

def export_results_to_txt(lines):
    with open(REPORT_FILE, "a", encoding="utf-8") as report:
        for line in lines:
            report.write(line + "\n")
    print(f"(These results were saved in {REPORT_FILE})")

def get_result_column(results, column):
    values = []
    for row in results:
        values.append(row[column])
    return values

def plot_bar_chart(title, group_name, value_name, results, horizontal):
    labels = get_result_column(results, RESULT_LABEL)
    values = get_result_column(results, RESULT_VALUE)
    plt.figure(figsize=CHART_SIZE)
    if horizontal:
        bars = plt.barh(labels, values, color=BAR_COLOR)
        plt.gca().invert_yaxis()
        plt.xlabel(value_name)
        plt.ylabel(group_name)
        plt.grid(axis="x", alpha=0.3)
    else:
        bars = plt.bar(labels, values, color=BAR_COLOR)
        plt.xlabel(group_name)
        plt.ylabel(value_name)
        plt.grid(axis="y", alpha=0.3)
    plt.bar_label(bars, fmt="%.1f", padding=3)
    plt.margins(0.08)
    plt.title(title)
    plt.tight_layout()
    plt.show()

def plot_stacked_chart(title, row_labels, column_labels, percentages):
    plt.figure(figsize=CHART_SIZE)
    bar_starts = []
    for i in range(len(row_labels)):
        bar_starts.append(0.0)
    for column in range(len(column_labels)):
        segment_sizes = []
        for row in percentages:
            segment_sizes.append(row[column])
        plt.barh(row_labels, segment_sizes, left=bar_starts, label=column_labels[column])
        for position in range(len(bar_starts)):
            bar_starts[position] += segment_sizes[position]
    plt.gca().invert_yaxis()
    plt.xlabel("Percentage of the accidents of each lighting condition")
    plt.ylabel("Lighting condition")
    plt.title(title)
    plt.legend(title="Most severe injury", loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3)
    plt.tight_layout()
    plt.show()

def analyze_traffic_by_period(traffic_matrix):
    title = "Average traffic density by time of day"
    print("""
This analysis groups traffic records by time of day and
averages the number of vehicles counted (vehicle_count).""")
    results = average_by_period(traffic_matrix, COL_VEHICLE_COUNT)
    conclusion = describe_highest_average(results, "time of day")
    lines = build_results_lines(title, ["Time of day", "Records", "Avg. vehicles"], results, conclusion)
    for line in lines:
        print(line)
    export_results_to_txt(lines)
    plot_bar_chart(title, "Time of day", "Average number of vehicles", results, False)

def analyze_traffic_by_speed(traffic_matrix):
    title = "Average traffic density by speed range"
    print(f"""\nThis analysis groups traffic records by average speed
in ranges of {SPEED_RANGE_WIDTH} and averages vehicle count.""")
    results = average_by_speed_range(traffic_matrix, COL_VEHICLE_COUNT)
    conclusion = describe_highest_average(results, "speed range")
    lines = build_results_lines(title, ["Speed range", "Records", "Avg. vehicles"], results, conclusion)
    for line in lines:
        print(line)
    export_results_to_txt(lines)
    plot_bar_chart(title, "Average speed range", "Average number of vehicles", results, False)

def analyze_accidents_by_period(accident_matrix):
    title = "Accidents by time of day"
    print("""
This analysis reads the hour of every accident and counts how
many happened in morning, afternoon, evening and night.""")
    results = count_categories(accident_matrix, COL_ACCIDENT_PERIOD, TIME_PERIODS)
    conclusion = describe_most_common(results, len(accident_matrix))
    lines = build_results_lines(title, ["Time of day", "Accidents", "Percentage"], results, conclusion)
    for line in lines:
        print(line)
    export_results_to_txt(lines)
    plot_bar_chart(title, "Time of day", "Percentage of accidents (%)", results, False)

def analyze_accidents_by_category(accident_matrix, title, column):
    print("""
This analysis counts how many accidents were recorded in each
category and which percentage of the total they represent.""")
    results = sort_results(count_categories(accident_matrix, column, []))
    conclusion = describe_most_common(results, len(accident_matrix))
    lines = build_results_lines(title, ["Category", "Accidents", "Percentage"], results, conclusion)
    for line in lines:
        print(line)
    export_results_to_txt(lines)
    chart_results = group_small_categories(results, MAX_CHART_CATEGORIES)
    plot_bar_chart(title, "Category", "Percentage of accidents (%)", chart_results, True)

def analyze_injuries_by_lighting(accident_matrix):
    title = "Injury severity by lighting condition"
    print("""
This analysis builds a cross table: one row per lighting
condition and one column per injury severity.""")
    row_labels, column_labels, table = build_cross_table(accident_matrix, COL_LIGHTING, COL_SEVERITY)
    percentages = calculate_row_percentages(table)
    rates = sort_results(calculate_injury_rates(row_labels, column_labels, table))
    highest = find_highest(rates)
    conclusion = "ANSWER: the lighting condition whose accidents cause injuries most often is '" + str(highest[RESULT_LABEL]) + "': " + f"{highest[RESULT_VALUE]:.1f}" + "% of its " + str(highest[RESULT_RECORDS]) + " accidents."
    conclusion += "\nNOTE: rows with very few accidents are less reliable."
    lines = build_results_lines(title, ["Lighting condition", "Accidents", "% with injury"], rates, conclusion)
    lines += build_cross_table_lines(row_labels, column_labels, percentages)
    for line in lines:
        print(line)
    export_results_to_txt(lines)
    plot_stacked_chart(title, row_labels, column_labels, percentages)

def show_welcome():
    print(f"""{"=" * 70}
TRAFFIC AND ACCIDENT ANALYSIS OF A BUSY INTERSECTION
{"=" * 70}
This program reads traffic and accident records and answers:
  - Which times have the highest traffic?
  - At which time are traffic accidents most common?
  - Under which conditions do most accidents happen?
Every answer is shown as a table, a sentence and a chart, and
it is also saved in the file {REPORT_FILE}.""")

def show_loaded_data(file_name, headers, matrix):
    if len(matrix) == 0:
        print(f"\n{file_name}: no data loaded")
        return
    print(f"\n{file_name}: matrix of {len(matrix)} rows x {len(matrix[0])} columns")
    names = []
    for header in headers:
        if header == "":
            names.append("record_number")
        else:
            names.append(header)
    print(f"Columns: {", ".join(names)}")

def show_menu():
    print(f"""
{"=" * 70}
MAIN MENU
{"=" * 70}
Traffic (file {TRAFFIC_FILE})
   1. Average traffic density by time of day
   2. Average traffic density by speed range
Accidents (file {ACCIDENTS_FILE})
   3. Accidents by time of day""")
    for option in CATEGORY_OPTIONS:
        print(f"   {option[0]}. {option[1]}")
    print(f"  {CROSS_TABLE_OPTION}. Injury severity by lighting condition")
    print(f"   {EXIT_OPTION}. Exit")

def read_integer(message, minimum, maximum):
    number = minimum - 1
    while number < minimum or number > maximum:
        text = input(message).strip()
        try:
            number = int(text)
        except ValueError:
            number = minimum - 1
        if number < minimum or number > maximum:
            print(f"Please type a whole number from {minimum} to {maximum}.")
    return number

def run_option(option, accident_matrix, traffic_matrix):
    if option == 1:
        analyze_traffic_by_period(traffic_matrix)
    elif option == 2:
        analyze_traffic_by_speed(traffic_matrix)
    elif option == 3:
        analyze_accidents_by_period(accident_matrix)
    elif option == CROSS_TABLE_OPTION:
        analyze_injuries_by_lighting(accident_matrix)
    elif option != EXIT_OPTION:
        for category in CATEGORY_OPTIONS:
            if category[0] == option:
                analyze_accidents_by_category(accident_matrix, category[1], category[2])

def main():
    show_welcome()
    max_rows = read_integer(
        "\nHow many rows of each file do you want to analyze? (" + str(MINIMUM_ROWS) + " to " + str(MAXIMUM_ROWS) + ", 10000 is a good sample): ",
        MINIMUM_ROWS, MAXIMUM_ROWS)
    accident_headers, accident_matrix = read_csv_as_matrix(ACCIDENTS_FILE, max_rows)
    traffic_headers, traffic_matrix = read_csv_as_matrix(TRAFFIC_FILE, max_rows)

    if len(accident_matrix) == 0 or len(traffic_matrix) == 0:
        print("The program cannot continue without data in both files.")
    else:
        accident_matrix = convert_numeric_values(accident_matrix)
        traffic_matrix = convert_numeric_values(traffic_matrix)
        add_period_column(accident_matrix)
        accident_headers.append("time_period")
        show_loaded_data(ACCIDENTS_FILE, accident_headers, accident_matrix)
        show_loaded_data(TRAFFIC_FILE, traffic_headers, traffic_matrix)
        start_report(len(accident_matrix), len(traffic_matrix))
        print("""\nTIP: every analysis opens a chart in a new window.
Close the chart window to come back to this menu.""")

        option = -1
        while option != EXIT_OPTION:
            show_menu()
            option = read_integer("\nChoose an option: ", EXIT_OPTION, LAST_OPTION)
            run_option(option, accident_matrix, traffic_matrix)
        print(f"\nGoodbye! Your results are saved in {REPORT_FILE}.")

main()
