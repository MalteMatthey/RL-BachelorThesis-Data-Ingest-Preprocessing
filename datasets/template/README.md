# DATASET NAME

## General Information

-   **Amount of Households**: [Number]
-   **Load Data Available**: Yes / No
-   **PV Data Available**: Yes / No
-   **Location**: [e.g., Karlsruhe, Germany]
-   **Data Format**: [e.g., CSV, JSON, HDF5]
-   **Link to Dataset**: [URL]
-   **Link to Scientific Description**: [URL]

## Household Information

### Household 1 ([Identifier/Name])

-   **Time Period**: [YYYY-MM-DD] - [YYYY-MM-DD]
-   **Sampling Interval**: [e.g., 15min, 1h, 1s]
-   **Measurement Units**:
    -   Load: [e.g., kW, W]
    -   PV Generation: [e.g., kW, W]
    -   Consumption: [e.g., kWh, aggregated kWh]
-   **Time Zone (Location)**: [e.g., UTC+2, CET]
-   **Time Zone (Dataset)**: [e.g., UTC, Local Time without DST]
-   **Data Completeness (No Gaps)**: Yes / No
    -   Explanation (if gaps exist): [Describe nature and extent of gaps]
-   **PV System Details**:
    -   Tilt Angle (degrees): [Number] / Unknown
    -   Azimuth Angle (degrees): [Number] / Unknown
    -   Capacity (kWp - Peak Power): [Number] / Unknown
    -   Performance Ratio: [Number or Percentage] / Unknown
    -   Temperature Model Key: [e.g., open_rack_glass_glass] / Unknown
    -   Module Temperature Coefficient (Power): [e.g., -0.004 1/C] / Unknown
-   **Household Characteristics**:
    -   Building Type: [e.g., Detached, Apartment, Semi-detached]
    -   Number of Occupants: [Number] / Unknown
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: [e.g., Flat Rate, Time-of-Use, Dynamic Pricing]
    -   Heat Pump: Yes / No / Unknown
    -   Air Conditioning (AC): Yes / No / Unknown
    -   Electric Vehicle (EV): Yes / No / Unknown
    -   Battery Storage System: Yes / No / Unknown
        -   Details (e.g., capacity kWh, power kW, chemistry): [Provide details if Yes]
-   **Other Household-Specific Notes**:
    -   [e.g., Specifics about heat pump operation, known anomalies]
    -   [...]

### Household 2 ([Identifier/Name])

_(Repeat the structure above for each household)_
...

## Electricity Price Information

Information and sources used to estimate electricity prices for the dataset, based on ENTSO-E gross data adjusted to net prices, including provider fees. Also provide information for common feed-in tariffs in that area. Provide formulas if possible.

## General Dataset Notes

-   [e.g., Information about the preprocessing script used, known limitations, overall data quality remarks]