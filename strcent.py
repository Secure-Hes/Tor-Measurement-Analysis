
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import sys

def analyze_lorenz_data(df, role_name):
    """
    Analyzes Tor relay role traffic concentration and computes data for a Lorenz curve.
    
    Assumes df has columns: ['fingerprint', 'count', 'weight']
    
    Returns a dictionary with data for the Lorenz plot, or None if data is empty.
    """
    # --- Data Cleaning ---
    df['count'] = pd.to_numeric(df['count'], errors='coerce')
    df['weight'] = pd.to_numeric(df['weight'], errors='coerce')
    df.dropna(subset=['fingerprint', 'count', 'weight'], inplace=True)
    df = df[df['weight'] > 0]
    df = df[df['count'] > 0]

    if df.empty:
        print(f"No valid data for {role_name} relays.\n")
        return None  # Return None if no data

    # --- Analysis ---
    # Sort by bandwidth weight (descending)
    df_sorted = df.sort_values(by='weight', ascending=False)
    total_traffic = df_sorted['count'].sum()
    total_relays = len(df_sorted)

    print(f"\n--- {role_name} Relay Concentration Analysis ---")
    print(f"Total Unique Relays: {total_relays}")
    print(f"Total Traffic (Selections): {int(total_traffic)}")

    # Top percentile analysis
    for p in [1, 5, 10, 20]:
        top_n = int(np.ceil((p / 100) * total_relays))
        top_share = df_sorted.head(top_n)['count'].sum() / total_traffic * 100
        print(f"Top {p}% ({top_n} relays) handle {top_share:.2f}% of traffic")

    # --- Gini Coefficient Calculation ---
    # For Lorenz curve, data must be sorted by count (ascending)
    count_sorted = np.sort(df_sorted['count'].values)
    x_lorenz = np.linspace(0.0, 1.0, len(count_sorted))
    y_lorenz = np.cumsum(count_sorted) / np.sum(count_sorted)
    
    # Calculate Gini using the trapezoidal rule
    gini = 1 - 2 * np.trapz(y_lorenz, x_lorenz)
    print(f"Gini Coefficient: {gini:.3f}")
    print("-" * 50)

    # Return the data for the combined plot
    return {
        "x": x_lorenz,
        "y": y_lorenz,
        "gini": gini,
        "role_name": role_name
    }


# --- MAIN SCRIPT ---
if __name__ == "__main__":
    
    # --- Configuration ---
    # If you have similar content or you were able to collect your data.  List your dataset files here. The script will analyze all of them.
   
    DATA_FILES = [
        "tor_data (0) .xlsx",
        "tor_data (1) .xlsx",
        "tor_data (2) .xlsx"
    ]
    # ---------------------

    print("Starting Tor Relay Concentration Analysis...\n")
    
    all_data = {}

    for file_path in DATA_FILES:
        print(f"=== Processing file: {file_path} ===")
        try:
            df = pd.read_excel(file_path)
        except FileNotFoundError:
            print(f"Error: The file '{file_path}' was not found.")
            print("Please make sure the file is in the same directory as the script.\n")
            continue
        except Exception as e:
            print(f"Error reading {file_path}: {e}\n")
            continue

        # --- Prepare DataFrames for each role ---
        # This part correctly slices the main DataFrame and renames columns
        # to match what the 'analyze_lorenz_data' function expects.
        try:
            guard_df = df[['guard_fingerprint', 'count', 'guard_weight']].copy()
            guard_df.columns = ['fingerprint', 'count', 'weight']

            middle_df = df[['middle_fingerprint', 'count.1', 'middle_weight']].copy()
            middle_df.columns = ['fingerprint', 'count', 'weight']

            exit_df = df[['exit_fingerprint', 'count.2', 'exit_weight']].copy()
            exit_df.columns = ['fingerprint', 'count', 'weight']
            
        except KeyError as e:
            print(f"Error: Column mismatch in {file_path}. Missing: {e}")
            print("Please ensure file has 'guard_fingerprint', 'count', 'count.1', 'count.2', etc.\n")
            continue

        # Run analysis for each role
        all_data[file_path] = {
            "Guard": analyze_lorenz_data(guard_df, f"Guard ({file_path})"),
            "Middle": analyze_lorenz_data(middle_df, f"Middle ({file_path})"),
            "Exit": analyze_lorenz_data(exit_df, f"Exit ({file_path})")
        }

    # --- Generate Combined Lorenz Curve Plot (using data from the first file) ---
    print("\nGenerating Combined Lorenz Curve Plot (Middle vs. Exit) for DS1...")
    
    ds0_data = all_data.get("tor_data (0) .xlsx")
    
    if ds0_data:
        middle_data = ds0_data.get("Middle")
        exit_data = ds0_data.get("Exit")
        
        plt.figure(figsize=(8, 6))
        
        # Check if data was successfully processed before plotting
        if middle_data:
            plt.plot(middle_data['x'], middle_data['y'], 
                     label=f"Middle Relays (G={middle_data['gini']:.3f})", 
                     color='blue', lw=2)
        
        if exit_data:
            plt.plot(exit_data['x'], exit_data['y'], 
                     label=f"Exit Relays (G={exit_data['gini']:.3f})", 
                     color='darkorange', lw=2)
        
        # Plot the line of perfect equality
        if middle_data or exit_data:
            plt.plot([0, 1], [0, 1], '--', color='gray', label='Perfect Equality (G=0.0)')
            
            plt.title('Lorenz Curve: Middle vs. Exit Relay Concentration (DS1)', fontsize=14)
            plt.xlabel('Cumulative Share of Relays', fontsize=12)
            plt.ylabel('Cumulative Share of Traffic', fontsize=12)
            plt.legend(loc='upper left')
            plt.grid(True, linestyle=":", alpha=0.7)
            plt.xlim(0.0, 1.0)
            plt.ylim(0.0, 1.0)
            
            plt.savefig("Middle_Exit_Lorenz_Combined.png", dpi=300)
            # plt.show()
            print("Combined plot saved as 'Middle_Exit_Lorenz_Combined.png'.")
        else:
            print("Could not generate combined plot. No valid Middle or Exit data found for DS1.")
    else:
        print("Could not find data for 'tor_data (0) .xlsx' to generate combined plot.")

    print("\n--- Analysis complete. ---")