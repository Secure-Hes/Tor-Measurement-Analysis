# Tor-Measurement-Analysis

This repository contains the dataset and analysis scripts accompanying the paper: **"An Empirical Measurement and Analysis of Circuit Construction in the Live Tor Network"**.

## Overview

This project provides a large-scale, ethically-collected dataset of live Tor circuit construction, offering a high-integrity snapshot of the network's emergent topology. The dataset comprises 88,124 circuits collected over a four-week period in 2025.

The primary goal is to provide an empirical baseline for understanding Tor's network-layer structure, particularly focusing on:
* **Relay Role Specialization**: How often do relays serve multiple roles?
* **Structural Centralization**: How often does a node get selected relays based on bandwidth?

## Dataset

The dataset is provided in three main aggregated CSV files, corresponding to the three measurement periods (DS0, DS1, DS2):
* `tor_data_0.csv`
* `tor_data_1.csv`
* `tor_data_2.csv`

Each file contains aggregated statistics for relays observed in the Guard, Middle, and Exit roles.

**Structure of Aggregated Files:**
* `fingerprint`: The anonymized relay fingerprint (first 8 characters visible, last 32 masked).
* `count`: The total number of times the relay was observed in that specific role.
* `weight`: The consensus bandwidth weight assigned to the relay.

**Anonymization**:
To protect relay privacy, the last 32 characters of each relay fingerprint have been masked with asterisks (`*`). IP addresses collected during the initial measurement were used *only* for immediate analysis (if applicable) and are *not* included in the published dataset.

**Raw Data Format (Not Published):**
The original collection script (`timetor.py`) logged circuits row-by-row with the following structure (IPs and full fingerprints are masked in published aggregated data):
`timestamp, circuit_id, guard_fingerprint, guard_ip, guard_weight, middle_fingerprint, middle_ip, middle_weight, exit_fingerprint, exit_ip, exit_weight`

## Scripts

* **`timetor.py`**: The Python script used for the original data collection. It uses the `stem` library to connect to a local Tor relay's control port and listen for `CIRC` events, logging details of successfully built 3-hop circuits initiated by the relay itself.
* **`tor_requests.py`**: A simple Python script using the `requests` library to generate traffic through the local Tor SOCKS proxy. This was used during data collection to ensure the relay actively built circuits.
* **`strcent.py`**: A Python script using `pandas` and potentially `matplotlib` to perform the traffic concentration analysis presented in the paper, specifically for generating **Lorenz curves** and calculating **Gini coefficients** to quantify inequality in traffic distribution.

## How to Use the Analysis Script (`strcent.py`)

1.  Ensure you have Python 3 and the necessary libraries installed (likely `pandas`, `numpy`, `matplotlib`). You can usually install them with:
    ```bash
    pip install pandas numpy matplotlib
    ```
2.  Place the `strcent.py` script in the same directory as the aggregated CSV dataset files (e.g., `tor_data_0_middles.csv`, `tor_data_0_exits.csv` - *Note: You may need separate files per role or adjust the script to handle combined files*).
3.  Modify the filenames inside `strcent.py` to match your dataset files.
4.  Run the script from your terminal:
    ```bash
    python strcent.py
    ```
5.  The script will likely output the calculated Gini coefficients and potentially display or save the Lorenz curve plots.

## Ethical Considerations

* **Non-Exit Relays**: Data was collected *only* from relays configured with `ExitPolicy reject *:*`. No user application data was decrypted or observed.
* **Public Metadata**: Only publicly available relay information (fingerprints, weights) was logged.
* **Passive Observation**: No active probing or network disruption occurred.
* **Data Anonymization**: Published data masks relay fingerprints.

## Citation

If you use this dataset or code in your research, please cite our paper:

*Sunkanmi Oluwadare and Jacques Bou Abdo. "An Empirical Measurement and Analysis of Circuit Construction in the Live Tor Network." [Conference/Journal Name, Year].*

## License

This project is licensed under the MIT License - see the LICENSE file for details. (***Suggestion: Add an MIT license file to your repository***)

## Contact

Sunkanmi Oluwadare - [oluwadse@mail.uc.edu](mailto:oluwadse@mail.uc.edu)
Jacques Bou Abdo - [bouabdjs@ucmail.uc.edu](mailto:bouabdjs@ucmail.uc.edu)
