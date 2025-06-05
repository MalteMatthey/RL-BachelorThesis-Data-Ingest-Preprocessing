# PV Generation and Consumption Dataset of an Estonian Residential Dwelling

## General Information

-   **Amount of Households**: 1
-   **Load Data Available**: Yes
-   **PV Data Available**: Yes
-   **Location**: Tallinn, Estonia
-   **Data Format**: CSV
-   **Link to Dataset**: https://data.taltech.ee/records/6hayh-x0h25
-   **Link to Scientific Description**: https://doi.org/10.1038/s41597-025-04747-w

## Household Information

### Household 1 (Estonian Residential Dwelling)

-   **Time Period**: 2023-01-01 - 2023-12-31
-   **Sampling Interval**: 10 seconds
-   **Measurement Units**:
    -   Load: kW
    -   PV Generation: kW
    -   Consumption: kW
-   **Time Zone (Location)**: Europe/Tallinn
-   **Time Zone (Dataset)**: Local Time (Europe/Tallinn) with mishandled DST transitions (see below)
-   **Data Completeness (No Gaps)**: No (but dataset provides synthetically filled version)
    -   Explanation (if gaps exist): Raw data has missing points. Scripts using K-Nearest Neighbors (KNN) imputation have been used and provided by the author of the dataset to fill short gaps in PV and meter-side data to generate the processed dataset. 1 more hour missing due to mishandled DST transition.
-   **PV System Details**:
    -   Tilt Angle (degrees): Unknown
    -   Azimuth Angle (degrees): Unknown
    -   Capacity (kWp - Peak Power): 5
    -   Performance Ratio: Unknown
    -   Temperature Model Key: Unknown
    -   Module Temperature Coefficient (Power): Unknown
-   **Household Characteristics**:
    -   Building Type: Residential House
    -   Number of Occupants: Unknown
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Yes
    -   Electric Vehicle (EV): Yes
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   PV system: 5 kW Rooftop PV array connected to AC Bus via 4.2kW 3-ϕ Inverter.
    -   Air conditioner: 0.44 kW (Cooling), 0.62 kW (Heating).
    -   Air to Water (ATW) Heat Pump: 2.5kW (Cooling), 2.6 kW (Heating).
    -   ATW Cylinder unit: 0.21 kW (Controller), 9 kW (Booster Heater).
    -   EV charger: 2.4 kW 1-ϕ.
    -   Other appliances: Microwave oven (0.9 kW), Coffee Maker (1 kW), Cooktop Hot Plate (4.6 kW), TV (0.103 kW), Vacuum Cleaner (1.5 kW), Ventilation (0.1 kW), Washing Machine (2.2 kW), Electric Sauna (10 kW), Lighting (0.25 kW).
    -   Logging Device: Camile Bauer PQ1000 (×2).
    -   Measurement Points: PV converter-side (current transformer, potential transformer) for PV generation; Utility meter-side (current transformer, potential transformer) for power exchange with the grid.
    -   Measured Parameters include: Per-phase mean/min/max power, Quadrant-wise mean/min/max power, mean/min/max power factor, System Voltage (mean, min, max), Mean/min/max Voltage between phase and neutral, Zero displacement voltage (mean, min, max).


## Electricity Price Information

### Feed-in Tariff:
In Estonia, you get the day-ahead electricity exchange price as a feed-in tariff. For systems up to 15kW, no taxes have to be paid ([source](https://www.emta.ee/uudised/oma-tarbest-ulejaava-elektri-muugil-tulumaksu-enam-tasuda-ei-tule)). There are also no grid fees, as these only apply to consumption ([source](https://www.elia.be/-/media/project/elia/elia-site/public-consultations/2023/20230214_annexe1_bijlage1-siapartners_elia_dynamic-and-injection-tariffs-benchmark.pdf)). The day-ahead electricity exchange price is therefore also the feed-in tariff.

### Dynamic Consumption Tariff:
The final electricity price for a consumer in Estonia comprises several elements. These include the wholesale market price for energy from the Nord Pool spot market, the supplier's operational margin, network fees for electricity transmission and distribution, a renewable energy surcharge, an electricity excise duty, and Value Added Tax (VAT). The data used to determine these components and their typical values were obtained from https://www.dayaheadmarket.eu/estonia, reflecting the Estonian electricity market conditions.

To estimate the final price per kWh primarily based on the variable Nord Pool spot price (`P_spot`), a simplified formula can be constructed. This involves consolidating relatively fixed per-kWh charges and an estimated portion of monthly fees into a constant, then applying VAT.

**Justification of Values for the Simplified Formula (derived from https://www.dayaheadmarket.eu/estonia data):**

-   **Supplier Margin (`M_supplier`)**: A value of 0.0045 €/kWh is used, based on Alexela’s "Börsihinnaga elektripakett" which details a margin of 0.45 cent/kWh.
-   **Monthly Supplier Fee (`GG_supplier_monthly`)**: A fee of 1.99 € is assumed, also from Alexela’s "Börsihinnaga elektripakett".
-   **Network Fee (per kWh) (`N_kwh`)**: A rate of 0.0135 €/kWh is applied. The provided data indicates per-kWh delivery tariffs are "on the order of ~1.0–1.7 cent/kWh in 2024". The average of these values ((0.010 + 0.017) / 2) is taken.
-   **Monthly Network Fee (`GG_network_monthly`)**: A figure of 2.00 € is used. The data suggests a fixed monthly access fee for distribution is "on the order of €1–3 per month"; a mid-range value has been selected.
-   **Renewable Support Fee (`EEG_surcharge`)**: This is set at 0.0084 €/kWh (0.84 eurocents per kWh) as per the 2025 rate.
-   **Electricity Excise (`S_excise`)**: This is 0.0021 €/kWh (0.21 c/kWh), based on the 2024 rate of €2.10 per MWh.
-   **VAT Rate (`VAT_rate`)**: A rate of 22% (or 0.22) is used, as applicable for before 2025.
-   **Assumed Monthly Consumption (`V_monthly`)**: To convert fixed monthly fees into an equivalent per-kWh charge for the simplified formula, an average monthly consumption of **200 kWh** is assumed. This figure significantly influences the per-kWh impact of fixed fees.

**Derivation of the Simplified Formula:**

1.  **Sum of fixed per-kWh charges (before VAT):**

    `Other_kWh_charges` = `M_supplier` + `N_kwh` + `EEG_surcharge` + `S_excise`

    `Other_kWh_charges` = 0.0045 + 0.0135 + 0.0084 + 0.0021 = 0.0285 €/kWh

2.  **Conversion of monthly fees to a per-kWh charge (before VAT), based on 200 kWh consumption:**

    `Monthly_fees_per_kWh` = (`GG_supplier_monthly` + `GG_network_monthly`) / `V_monthly`

    `Monthly_fees_per_kWh` = (1.99 € + 2.00 €) / 200 kWh = 3.99 € / 200 kWh = 0.01995 €/kWh

3.  **Total charges added to `P_spot` (before VAT):**

    `C_added_before_VAT` = `Other_kWh_charges` + `Monthly_fees_per_kWh`

    `C_added_before_VAT` = 0.0285 + 0.01995 = 0.04845 €/kWh

4.  **Formula including `P_spot` and VAT:**

    `Final Price per kWh` = (`P_spot` + `C_added_before_VAT`) * (1 + `VAT_rate`)

    `Final Price per kWh` = (`P_spot` + 0.04845) * 1.22

5.  **Simplified linear formula:**
    `Final Price per kWh` = 1.22 * `P_spot` + (0.04845 * 1.22)

    `Final Price per kWh` = 1.22 * `P_spot` + 0.059109

**Final Simplified Formula:**

The estimated final electricity price per kWh can be calculated using the following formula, where `P_spot` is the Nord Pool spot price in €/kWh:

**`Final Price per kWh (€) = 1.22 * P_spot + 0.059109`**

Where:
-   `P_spot` represents the hourly Nord Pool spot price for Estonia in €/kWh.
-   The constant `0.059109` €/kWh approximates the sum of the selected supplier margin, network fees (variable and a portion of fixed fees based on an assumed 200 kWh monthly consumption), renewable energy surcharge, and electricity excise, all inclusive of 22% VAT.

**Important Considerations:**
-   This formula provides an estimation based on specific assumptions (Alexela tariff for margin and supplier fee, average network fees, and an assumed 200 kWh monthly consumption for allocating fixed monthly charges).
-   Actual electricity prices will differ based on the consumer's specific energy supplier, chosen tariff, actual energy consumption (which alters the per-kWh impact of fixed monthly fees), and any future modifications to regulated fees or taxes.


## General Dataset Notes

-   The dataset includes raw data (separated month-wise) and processed data (outcomes from Python scripts).
    -   Only the processed data is being used in this project, the raw data can be downloaded from source.
-   **Timezone and DST Handling**:
    -   The dataset timestamps are in Europe/Tallinn (local Estonia time) but Daylight Saving Time (DST) shifts were mishandled.
    -   **Observations**:
        -   DST start (2023-03-26): Timestamps between 03:00 and 04:00 appear at constant values (the missing hour was not skipped but filled with constant data).
        -   DST end (2023-10-29): There is no repeated hour; 02:00–03:00 is continuous instead of being doubled as expected.
    -   **Preprocessing script handles it like that:**:Drum of a Sister Eastland marked Anand that's. 
        1.  **Remove** the constant-filled hour during DST start (e.g., data for 2023-03-26 03:00-03:59:50).
        2.  **Insert** a synthetic fallback hour during DST end (e.g., create placeholder data or use imputation for the repeated 02:00-02:59:50 hour on 2023-10-29).
        3.  **Convert** all timestamps from Europe/Tallinn to UTC before ingesting into a database or for further analysis to ensure consistency.