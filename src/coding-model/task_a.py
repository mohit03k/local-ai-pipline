# write a function that reads a CSV and totals a column

import pandas as pd


def total_column(csv_file_path, column_name):
    """
    Reads a CSV file and totals the specified column.

    Parameters:
        csv_file_path (str): The path to the CSV file.
    column_name (str): The name of the column to total.

    Returns:
        float: The total of the specified column.
    """
    # Read the CSV file into a DataFrame
    df = pd.read_csv(csv_file_path)

    # Check if the column exists in the DataFrame
    if column_name not in df.columns:
        raise ValueError(f"The column '{column_name}' does not exist in the CSV file.")

    # Calculate the total of the specified column
    total = df[column_name].sum()

    return total


# Example usage:
# csv_file_path = 'path_to_your_csv_file.csv'
# column_name = 'YourColumnName'
# total = total_column(csv_file_path, column_name)

total = total_column("./sales_100.csv", "sales")

print("total:", total)
