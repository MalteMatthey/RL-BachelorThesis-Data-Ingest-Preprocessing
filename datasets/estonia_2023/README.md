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
The final electricity price for a consumer in Estonia comprises several elements: the wholesale market price for energy from the Nord Pool spot market, the supplier's operational margin, network fees, renewable energy surcharge, electricity excise duty, and Value Added Tax (VAT). The data for these components and their typical values are sourced from [dayaheadmarket.eu/estonia](https://www.dayaheadmarket.eu/estonia).

The Nord Pool spot price (`P_spot`) is provided in €/MWh. To estimate the final price per MWh, all constants must be converted from €/kWh to €/MWh (multiply by 1000).

**Constants (converted to €/MWh):**
- Supplier Margin: 0.0045 €/kWh × 1000 = 4.5 €/MWh
- Network Fee: 0.0135 €/kWh × 1000 = 13.5 €/MWh
- Renewable Support Fee: 0.0084 €/kWh × 1000 = 8.4 €/MWh
- Electricity Excise: 0.0021 €/kWh × 1000 = 2.1 €/MWh
- Monthly Supplier Fee: 0.01995 €/kWh × 1000 = 19.95 €/MWh

**Sum of fixed charges (before VAT):**
`C_added_before_VAT` = 4.5 + 13.5 + 8.4 + 2.1 + 19.95 = 48.45 €/MWh

**Formula including VAT (22%):**
`Final Price per MWh` = (`P_spot` + 48.45) × 1.22

**Simplified linear formula:**
`Final Price per MWh` = 1.22 × `P_spot` + (48.45 × 1.22)  
`Final Price per MWh` = 1.22 × `P_spot` + 59.109

**Final Simplified Formula:**

The estimated final electricity price per MWh is:

**`Final Price per MWh (€) = 1.22 * P_spot + 59.109`**

Where:
- `P_spot` is the hourly Nord Pool spot price for Estonia in €/MWh.
- The constant `59.109` €/MWh approximates the sum of supplier margin, network fees, renewable energy surcharge, electricity excise, and monthly fees (assuming 200 kWh/month), all inclusive of 22% VAT.

**Note:**  
This formula is an estimation based on specific assumptions (Alexela tariff, average network fees, and 200 kWh/month consumption). Actual prices may vary depending on supplier, tariff, consumption, and future changes to fees or taxes.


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