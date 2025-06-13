# WPuQ Dataset Lower Saxony
Dataset on electrical single-family house and heat pump load profiles in Germany (WPuQ)

## General Information

-   **Amount of Households**: 38 (for individual detailed measurements, aggregated data for 68 households at substation also available)
-   **Load Data Available**: Yes (household and separate heat pump load)
-   **PV Data Available**: Yes (for some households, and 3 dedicated PV systems near the district)
-   **Location**: 
    -  Hamelin, Germany 
    -  All households near Hamelin
    -  Postal code: 31785
    -  Coordinates: lat: 52.10397, lon: 9.35623
-   **Data Format**: HDF5
-   **Link to Dataset**: [https://doi.org/10.5281/zenodo.5642902](https://doi.org/10.5281/zenodo.5642902)
-   **Link to Scientific Description**: [https://doi.org/10.1038/s41597-022-01156-1](https://doi.org/10.1038/s41597-022-01156-1)

## Household Information

**Note:** The dataset contains 38 individual households. Below is a general description followed by household specific descriptions for all relevant households with low data gaps.

### Household (General information valid for all)

-   **Sampling Interval**: 10s (original), also aggregated to 1min, 15min, 60min
-   **Measurement Units**:
    -   Load: W (active power P), VA (apparent power S), VAR (reactive power Q) for household and heat pump separately. Also V (voltage), A (current), PF (power factor).
        -   When PV System is installed, the PV Generation and Load are aggregated (negative load values are possible).
    -   PV Generation: W (AC-side active power, for households with PV and for reference systems).
-   **Time Zone (Location)**: CET/CEST (Northern Germany)
-   **Time Zone (Dataset)**: UTC (UNIX timestamp, seconds since 1970-01-01 00:00:00 UTC)
-   **Other Household-Specific Notes**:
    -   All households are equipped with solar thermal systems for Domestic Hot Water (DHW).
    -   Separate electrical meters for household load and heat pump load.
    -   Corresponding weather data (outdoor air temperature, wind speed, relative humidity, solar global radiation) and district heating network temperatures (flow and return) are provided in separate files.

<details>
<summary>Household 1 (SFH3)</summary>

-   **Time Period**: 2018-05-06 05:45:00 - 2020-12-31 23:45:00
-   **Data Completeness (No Gaps)**: Yes
    -   Explanation (if gaps exist): Data availability 99.3%, considered very complete.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 2
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   No PV system.
    -   No ventilation system.

</details>

<details>
<summary>Household 2 (SFH4)</summary>

-   **Time Period**: 2018-05-06 10:15:00 - 2020-12-31 23:45:00
-   **Data Completeness (No Gaps)**: Yes
    -   Explanation (if gaps exist): Data availability 99.1%, considered very complete.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 2
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   No PV system.
    -   No ventilation system.

</details>

<details>
<summary>Household 3 (SFH5)</summary>

-   **Time Period**: 2018-09-05 10:30:00 - 2020-12-31 23:45:00
-   **Data Completeness (No Gaps)**: Yes
    -   Explanation (if gaps exist): Data availability 96.6%, considered highly complete.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 3
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   No PV system.
    -   Has a ventilation system.

</details>

<details>
<summary>Household 4 (SFH9)</summary>

-   **Time Period**: 2018-05-07 08:45:00 - 2020-12-31 23:45:00
-   **Data Completeness (No Gaps)**: Yes
    -   Explanation (if gaps exist): Data availability 99.1%, considered very complete.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 4
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   No PV system.
    -   Has a ventilation system.

</details>

<details>
<summary>Household 5 (SFH12)</summary>

-   **Time Period**: 2018-05-13 07:15:00 - 2020-12-31 23:45:00
-   **Data Completeness (No Gaps)**: Yes
    -   Explanation (if gaps exist): Data availability 98.6%, considered very complete.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 2
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   No PV system.
    -   No ventilation system.

</details>

<details>
<summary>Household 6 (SFH14)</summary>

-   **Time Period**: 2018-05-13 12:30:00 - 2020-12-31 23:45:00
-   **Data Completeness (No Gaps)**: Yes
    -   Explanation (if gaps exist): Data availability 98.6%, considered very complete.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 2
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   No PV system.
    -   No ventilation system.

</details>

<details>
<summary>Household 7 (SFH16)</summary>

-   **Time Period**: 2018-05-14 09:00:00 - 2020-12-31 23:45:00
-   **Data Completeness (No Gaps)**: Yes
    -   Explanation (if gaps exist): Data availability 98.5%, considered very complete.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 4
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   No PV system.
    -   Has a ventilation system.

</details>

<details>
<summary>Household 8 (SFH18)</summary>

-   **Time Period**: 2018-05-15 08:45:00 - 2020-12-31 23:45:00
-   **Data Completeness (No Gaps)**: Yes
    -   Explanation (if gaps exist): Data availability 98.3%, considered very complete.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 2
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   No PV system.
    -   No ventilation system.

</details>

<details>
<summary>Household 9 (SFH20)</summary>

-   **Time Period**: 2018-11-14 15:30:00 - 2020-12-31 23:45:00
-   **Data Completeness (No Gaps)**: No
    -   Explanation (if gaps exist): Data availability 81.4%. Notable gaps visible, e.g., around Sep-Oct 2018 and later periods.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 4
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   No PV system.
    -   No ventilation system.

</details>

<details>
<summary>Household 10 (SFH26)</summary>

-   **Time Period**: 2018-05-21 07:30:00 - 2020-07-02 12:45:00
-   **Data Completeness (No Gaps)**: Yes
    -   Explanation (if gaps exist): Data availability 97.8%, considered highly complete.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 1
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   Has a 0.75 kWp (estimated) PV system.
    -   PV generation and Consumption are aggregated (negative values possible).
    -   No ventilation system.

</details>

<details>
<summary>Household 11 (SFH27)</summary>

-   **Time Period**: 2018-05-21 09:00:00 - 2020-12-31 23:45:00
-   **Data Completeness (No Gaps)**: Yes
    -   Explanation (if gaps exist): Data availability 97.7%, considered highly complete.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 1
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   No PV system.
    -   No ventilation system.

</details>

<details>
<summary>Household 12 (SFH28)</summary>

-   **Time Period**: 2018-05-21 13:45:00 - 2020-12-31 23:45:00
-   **Data Completeness (No Gaps)**: Yes
    -   Explanation (if gaps exist): Data availability 97.5%, considered highly complete.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 3
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   No PV system.
    -   No ventilation system.

</details>

<details>
<summary>Household 13 (SFH29)</summary>

-   **Time Period**: 2018-05-22 07:30:00 - 2020-12-31 23:45:00
-   **Data Completeness (No Gaps)**: Yes
    -   Explanation (if gaps exist): Data availability 97.7%, considered highly complete.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 2
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   No PV system.
    -   No ventilation system.

</details>

<details>
<summary>Household 14 (SFH30)</summary>

-   **Time Period**: 2018-05-22 11:15:00 - 2020-12-31 23:45:00
-   **Data Completeness (No Gaps)**: Yes
    -   Explanation (if gaps exist): Data availability 97.7%, considered highly complete.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 3
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   No PV system.
    -   No ventilation system.

</details>

<details>
<summary>Household 15 (SFH32)</summary>

-   **Time Period**: 2018-05-27 10:00:00 - 2020-12-31 23:45:00
-   **Data Completeness (No Gaps)**: Yes
    -   Explanation (if gaps exist): Data availability 97.1%, considered highly complete.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 4
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   No PV system.
    -   No ventilation system.

</details>

<details>
<summary>Household 16 (SFH33)</summary>

-   **Time Period**: 2018-05-27 10:00:00 - 2020-07-02 12:45:00
-   **Data Completeness (No Gaps)**: Yes
    -   Explanation (if gaps exist): Data availability 97.1%, considered highly complete.
-   **Household Characteristics**:
    -   Building Type: Single-family house
    -   Number of Occupants: 2
-   **Key Devices / Systems**:
    -   Electricity Tariff Structure: Unknown
    -   Heat Pump: Yes
    -   Air Conditioning (AC): Unknown
    -   Electric Vehicle (EV): Unknown
    -   Battery Storage System: No
        -   Details (e.g., capacity kWh, power kW, chemistry): N/A
-   **Other Household-Specific Notes**:
    -   Has a 4 kWp PV system.
    -   PV generation and Consumption are aggregated (negative values possible).
    -   No ventilation system.

</details>

<details>
<summary>PV System 1 (East)</summary>

### PV System 1 (East)

-   **Time Period**: 2018-03-07 - 2020-12-31
-   **Sampling Interval**: 10 seconds (Original measurement interval; data also provided in aggregated resolutions of 1 min, 15 min, 60 min)
-   **Measurement Units**:
    -   PV Generation: W (Active Power P measured at the AC-side)
-   **Data Completeness (No Gaps)**: No
    -   Explanation (if gaps exist): Data completeness for the three standalone PV systems is not explicitly detailed with a chart like for household data (Fig. 3). The paper states the data is available in the HDF5 files (Table 3 lists PV1/EAST). General data handling indicates that any gaps would follow similar patterns or reasons as household data (technical failures, disconnections).
-   **PV System Details**:
    -   Tilt Angle (degrees): 10
    -   Azimuth Angle (degrees): 97 (Calculated from -83° orientation where 0° = South, measuring clockwise from North as 180° - 83° = 97°)
    -   Capacity (kWp - Peak Power): 19.5
    -   Performance Ratio: 0.85
    -   Temperature Model Key: open_rack_glass_polymer
    -   Module Temperature Coefficient (Power): -0.42 %/°C
-   **Other PV-Specific Notes**:
    -   This is one of three PV systems measured near the district, not directly tied to one of the 38 households' internal circuits for the primary load profile study.
    -   Inverter: Fronius Symo 20.0-3-M 
    -   Number of Modules (Solarfabrik Vision 60 poly): 78

</details>

<details>
<summary>PV System 2 (West)</summary>

### PV System 2 (West)

-   **Time Period**: 2018-03-07 - 2020-12-31
-   **Sampling Interval**: 10 seconds (Original measurement interval; data also provided in aggregated resolutions of 1 min, 15 min, 60 min)
-   **Measurement Units**:
    -   PV Generation: W (Active Power P measured at the AC-side)
-   **Data Completeness (No Gaps)**: No
    -   Explanation (if gaps exist): Data completeness for the three standalone PV systems is not explicitly detailed with a chart like for household data (Fig. 3). The paper states the data is available in the HDF5 files (Table 3 lists PV1/WEST). General data handling indicates that any gaps would follow similar patterns or reasons as household data.
-   **PV System Details**:
    -   Tilt Angle (degrees): 10
    -   Azimuth Angle (degrees): 277 (Calculated from 97° orientation where 0° = South, measuring clockwise from North as 180° + 97° = 277°)
    -   Capacity (kWp - Peak Power): 19.5
    -   Performance Ratio: 0.85
    -   Temperature Model Key: open_rack_glass_polymer
    -   Module Temperature Coefficient (Power): -0.42 %/°C
-   **Other PV-Specific Notes**:
    -   This is one of three PV systems measured near the district.
    -   Inverter: Fronius Symo 20.0-3-M
    -   Number of Modules (Solarfabrik Vision 60 poly): 78

</details>

<details>
<summary>PV System 3 (South)</summary>

### PV System 3 (South)

-   **Time Period**: 2018-03-07 - 2020-12-31
-   **Sampling Interval**: 10 seconds (Original measurement interval; data also provided in aggregated resolutions of 1 min, 15 min, 60 min)
-   **Measurement Units**:
    -   PV Generation: W (Active Power P measured at the AC-side)
-   **Data Completeness (No Gaps)**: No
    -   Explanation (if gaps exist): Data completeness for the three standalone PV systems is not explicitly detailed with a chart like for household data (Fig. 3). The paper states the data is available in the HDF5 files (Table 3 lists PV1/SOUTH). General data handling indicates that any gaps would follow similar patterns or reasons as household data.
-   **PV System Details**:
    -   Tilt Angle (degrees): 30
    -   Azimuth Angle (degrees): 175 (Calculated from -5° orientation where 0° = South, measuring clockwise from North as 180° - 5° = 175°)
    -   Capacity (kWp - Peak Power): 14.5
    -   Performance Ratio: 0.85
    -   Temperature Model Key: open_rack_glass_polymer
    -   Module Temperature Coefficient (Power): -0.42 %/°C
-   **Other PV-Specific Notes**:
    -   This is one of three PV systems measured near the district.
    -   The paper states: "We use the south-oriented system to estimate electricity generation of the buildings in the district with PV panels installed." (Caption of Table 2).
    -   Inverter: Fronius Symo 15.0-3-M
    -   Number of Modules (Solarfabrik Vision 60 poly): 58
</details>


## Electricity Price Information

### Dynamic feed-in Tariff Formula

As of 05.06.2025, there are no dynamic feed-in tariffs in Germany. Instead, a fixed price per kWh is paid for feed-in. The applicable prices are shown in the table below, sourced from [this website](https://www.sfv.de/einspeiseverguetung).

<details>
<summary>Pricing Table</summary>

| Commissioning Date | up to 10 kWp (ct/kWh) | 10 - 40 kWp (ct/kWh) |
|--------------------|-----------------------|----------------------|
| 01.01.2017         | 12.30                 | 11.96                |
| 01.02.2017         | 12.30                 | 11.96                |
| 01.03.2017         | 12.30                 | 11.96                |
| 01.04.2017         | 12.30                 | 11.96                |
| 01.05.2017         | 12.27                 | 11.93                |
| 01.06.2017         | 12.24                 | 11.90                |
| 01.07.2017         | 12.20                 | 11.87                |
| 01.08.2017         | 12.20                 | 11.87                |
| 01.09.2017         | 12.20                 | 11.87                |
| 01.10.2017         | 12.20                 | 11.87                |
| 01.11.2017         | 12.20                 | 11.87                |
| 01.12.2017         | 12.20                 | 11.87                |
| 01.01.2018         | 12.20                 | 11.87                |
| 01.02.2018         | 12.20                 | 11.87                |
| 01.03.2018         | 12.20                 | 11.87                |
| 01.04.2018         | 12.20                 | 11.87                |
| 01.05.2018         | 12.20                 | 11.87                |
| 01.06.2018         | 12.20                 | 11.87                |
| 01.07.2018         | 12.20                 | 11.87                |
| 01.08.2018         | 12.08                 | 11.74                |
| 01.09.2018         | 11.95                 | 11.62                |
| 01.10.2018         | 11.83                 | 11.50                |
| 01.11.2018         | 11.71                 | 11.38                |
| 01.12.2018         | 11.59                 | 11.27                |
| 01.01.2019         | 11.47                 | 11.15                |
| 01.02.2019         | 11.35                 | 11.03                |
| 01.03.2019         | 11.23                 | 10.92                |
| 01.04.2019         | 11.11                 | 10.81                |
| 01.05.2019         | 10.95                 | 10.65                |
| 01.06.2019         | 10.79                 | 10.50                |
| 01.07.2019         | 10.64                 | 10.34                |
| 01.08.2019         | 10.48                 | 10.19                |
| 01.09.2019         | 10.33                 | 10.04                |
| 01.10.2019         | 10.18                 | 9.90                 |
| 01.11.2019         | 10.08                 | 9.79                 |
| 01.12.2019         | 9.97                  | 9.69                 |
| 01.01.2020         | 9.87                  | 9.59                 |
| 01.02.2020         | 9.72                  | 9.45                 |
| 01.03.2020         | 9.58                  | 9.31                 |
| 01.04.2020         | 9.44                  | 9.18                 |
| 01.05.2020         | 9.30                  | 9.04                 |
| 01.06.2020         | 9.17                  | 8.91                 |
| 01.07.2020         | 9.03                  | 8.78                 |
| 01.08.2020         | 8.90                  | 8.65                 |
| 01.09.2020         | 8.77                  | 8.53                 |
| 01.10.2020         | 8.64                  | 8.40                 |
| 01.11.2020         | 8.48                  | 8.24                 |
| 01.12.2020         | 8.32                  | 8.09                 |
| 01.01.2021         | 8.16                  | 7.93                 |
| 01.02.2021         | 8.04                  | 7.81                 |
| 01.03.2021         | 7.92                  | 7.70                 |
| 01.04.2021         | 7.81                  | 7.59                 |
| 01.05.2021         | 7.69                  | 7.47                 |
| 01.06.2021         | 7.58                  | 7.36                 |
| 01.07.2021         | 7.47                  | 7.25                 |
| 01.08.2021         | 7.36                  | 7.15                 |
| 01.09.2021         | 7.25                  | 7.04                 |
| 01.10.2021         | 7.14                  | 6.94                 |
| 01.11.2021         | 7.03                  | 6.83                 |
| 01.12.2021         | 6.93                  | 6.73                 |
| 01.01.2022         | 6.83                  | 6.63                 |
| 01.02.2022         | 6.73                  | 6.53                 |
| 01.03.2022         | 6.63                  | 6.44                 |
| 01.04.2022         | 6.53                  | 6.34                 |
| 01.05.2022         | 6.43                  | 6.25                 |
| 01.06.2022         | 6.34                  | 6.15                 |
| 01.07.2022         | 6.24                  | 6.06                 |
| from 01.08.2022    | 8.20                  | 7.10                 |
| from 01.02.2024    | 8.11                  | 7.03                 |
| from 16.05.2024    | 8.11                  | 7.03                 |
| from 01.08.2024    | 8.03                  | 6.95                 |
| from 01.02.2025    | 7.94                  | 6.88                 |

</details>


There is no formula for the feed-in tariff; instead, the value is a fixed constant from the table above, depending on the commissioning date and system size. The value is given in ct/kWh. To convert to EUR/MWh (as expected by the Household API), multiply by 10:

`EUR/MWh = (ct/kWh ÷ 100) × 1000 = ct/kWh × 10`

### Dynamic Electricity Tariff Formula - Tado

This document outlines a formula to calculate the **effective hourly cost per MWh** for a dynamic electricity consumption tariff in Germany. This cost includes all variable charges for that hour plus a proportion of all fixed annual fees. The 'tado° Home Hourly' tariff, offered by Tado in partnership with aWATTar, serves as a concrete example due to its transparent pricing.

The reference [tariff sheet (PDF)](./tado-Home-Hourly-Tarifblatt.pdf), detailing prices for Hamelin as of 05.06.2025, is included. This tariff is for customers with smart meters (iMS).

#### Tariff Structure Overview

The tado° Home Hourly tariff includes:

1.  **Variable Energy Price:** The hourly Day-Ahead EPEX Spot DE market price, plus Value Added Tax (VAT).
2.  **Fixed Consumption-Based Surcharges (per kWh/MWh):** Gross charges for procurement, grid usage, levies, and taxes.
3.  **Fixed Annual Base Fee:** A gross monthly fee covering metering and other fixed operational costs, annualized.

(The "Preisaufstellung" in the PDF details these components, mostly as gross values.)

#### Cost Components (from tado° Home Hourly PDF, Page 2)

*   **VAT Rate:** 19% (0.19)
*   **Fixed Consumption-Based Surcharges (Gross):** 17.887 Cent/kWh.
    *   This sums up the *Arbeitspreis* (consumption-based price) components beyond the EPEX spot price itself (e.g., grid fees, levies, energy procurement surcharge).
    *   Converted to EUR/MWh: `17.887 Cent/kWh * (1 EUR / 100 Cent) * (1000 kWh / 1 MWh) = 178.87 EUR/MWh`
*   **Annual Base Fee (Gross):** 10.65 EUR/Month.
    *   Annualized: `10.65 EUR/Month * 12 Months = 127.80 EUR/Year`

#### Formula for Effective Hourly Cost per MWh

This formula calculates the total effective cost for energy consumed in a specific hour, incorporating all fees and taxes, including a prorated share of the annual base fee.

`Effective_Hourly_Cost_EUR_MWh = (Hourly_EPEX_Spot_Price_Net_EUR_MWh * (1 + VAT_Rate)) + Fixed_Surcharges_EUR_MWh + (Annual_Base_Fee_EUR / Annual_Consumption_MWh)`

Substituting the values from the Tado tariff:

`Effective_Hourly_Cost_EUR_MWh = (Hourly_EPEX_Spot_Price_Net_EUR_MWh * 1.19) + 178.87 + (127.80 / Annual_Consumption_MWh)`

Where:

*   `Effective_Hourly_Cost_EUR_MWh`: The final effective cost for the consumer for energy used in that specific hour, in EUR per MWh.
*   `Hourly_EPEX_Spot_Price_Net_EUR_MWh`: The *net* (before VAT) EPEX Spot DE market price for that specific hour, in EUR per MWh.
*   `VAT_Rate`: The Value Added Tax rate (e.g., 0.19 for 19%).
*   `Fixed_Surcharges_EUR_MWh`: The sum of all fixed gross consumption-based surcharges applied per MWh (178.87 EUR/MWh in this example).
*   `Annual_Base_Fee_EUR`: The total gross annual base fee (127.80 EUR in this example).
*   `Annual_Consumption_MWh`: The total annual electricity consumption in MWh (used to prorate the annual base fee).

**Note:** The fixed components are based on the provided tariff sheet and may vary for other locations, times, or providers. This formula helps understand the true cost of consumption during a specific hour when considering all tariff elements.


## General Dataset Notes
-   The dataset is named WPuQ.
-   Data processing code (Python3) for download, restructuring, validation, and visualization is available on GitHub: [https://github.com/ISFH/WPuQ](https://github.com/ISFH/WPuQ).
-   Metadata is available in a `datapackage.json` file accompanying the dataset on Zenodo.
-   The dataset was validated internally (comparing different measurements that should yield similar results) and externally against standard load profiles, with no major inconsistencies found.
