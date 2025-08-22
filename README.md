# Household Data Ingest Preprocessing

This repository contains a collection of scripts and a standardized framework for downloading, cleaning, and preprocessing various household energy consumption and PV generation datasets. The primary goal is to transform disparate data formats into a unified JSON structure suitable for the ingest endpoint of the [Data Management Service](https://gitlab.kit.edu/kit/aifb/BIS/abschlussarbeiten/2025/ba_matthey_rl/household_data_server).

## Table of Contents
- [Overview](#overview)
- [Project Structure](#project-structure)
- [Core Concepts](#core-concepts)
- [Getting Started](#getting-started)
  - [Prerequisites](#prerequisites)
  - [Installation](#installation)
  - [Configuration](#configuration)
- [How to Run a Preprocessor](#how-to-run-a-preprocessor)
- [How to Add a New Dataset](#how-to-add-a-new-dataset)
- [Available Datasets](#available-datasets)

---

## Overview

Working with public energy datasets presents several challenges:
-   **Varied Formats**: Data comes in different file types (CSV, HDF5, etc.), with inconsistent column names, time formats, and units.
-   **Data Quality Issues**: Datasets often contain missing values, duplicate timestamps, and artifacts from Daylight Saving Time (DST) transitions.
-   **Lack of Standardization**: Each dataset requires a unique approach for parsing and analysis.

This project provides a robust framework to address these challenges. It uses a modular, inheritance-based approach where each dataset has its own preprocessor that inherits from a common `BasePreprocessor`. This ensures that every processed dataset conforms to the same output format, which is then validated before being saved.

## Project Structure

The repository is organized into the following key directories:

```
.
├── datasets/
│   ├── estonia_2023/
│   │   ├── estonia_2023_downloader.py
│   │   ├── estonia_2023_preprocessor.py
│   │   └── README.md
│   ├── lower_saxony/
│   │   ├── lower_saxony_downloader.py
│   │   ├── lower_saxony_preprocessor.py
│   │   └── README.md
│   └── template/
│       ├── template_downloader.py
│       └── template_preprocessor.py
│
├── utility/
│   ├── b2_downloader.py
│   ├── base_preprocessor.py
│   ├── constants.py
│   └── ingest_format_validator.py
│
├── data_analysis/
│   ├── plot_load_json.py
│   └── ... (other analysis scripts)
│
├── .env.example
├── README.md
└── requirements.txt
```

-   **`datasets/`**: Contains subdirectories for each individual dataset. Each subdirectory includes:
    -   A `_downloader.py` script to fetch the raw data.
    -   A `_preprocessor.py` script to clean and format the data.
    -   A `README.md` with detailed information about the specific dataset.
    -   The final `ingest_api_*.json` output files.

-   **`utility/`**: A collection of shared modules that form the core of the framework.
    -   `b2_downloader.py`: A client for downloading files from a Backblaze B2 bucket.
    -   `base_preprocessor.py`: An abstract base class that defines the structure for all preprocessors.
    -   `constants.py`: Stores shared constants like filename prefixes.
    -   `ingest_format_validator.py`: A script to validate the structure and content of the final JSON output.

-   **`data_analysis/`**: Jupyter notebooks and Python scripts for analyzing and visualizing the preprocessed data.

-   **`.env.example`**: A template for the required environment variables.

## Core Concepts

### The Preprocessing Pipeline

The framework operates on a simple pipeline for each dataset:

1.  **Download**: The `_downloader.py` script, specific to each dataset, fetches the raw data files from their source (e.g., a Backblaze B2 bucket) and places them in the dataset's directory.
2.  **Process**: The `_preprocessor.py` script reads the raw data. It performs all necessary cleaning, transformation, and resampling operations. This includes handling missing values, correcting timestamps, converting units, and handling DST issues.
3.  **Validate & Save**: The preprocessor uses methods inherited from `BasePreprocessor` to invoke the `ingest_format_validator.py`. If the generated JSON data conforms to the required API format, it is saved to a file with the standard `ingest_api_*.json` naming convention.

### `BasePreprocessor`

This abstract class (`utility/base_preprocessor.py`) is the cornerstone of the framework. Any new dataset preprocessor **must** inherit from it and implement two key methods:
-   `process_consumption_data(self) -> Optional[str]`: Logic for processing load/consumption data.
-   `process_generation_data(self) -> Optional[str]`: Logic for processing PV generation data.

The base class provides the complete workflow orchestration, including file path resolution, validation, and saving, via its `run_preprocessing()` method.

## Getting Started

### Prerequisites
-   Python 3.8 or higher

### Installation

1.  **Clone the repository:**
    ```sh
    git clone https://gitlab.kit.edu/kit/aifb/BIS/abschlussarbeiten/2025/ba_matthey_rl/household-data-ingest-preprocessing.git
    cd household-data-ingest-preprocessing
    ```

2.  **Install dependencies:**
    ```sh
    pip install -r requirements.txt
    ```

### Configuration

The data downloaders require API credentials for the Backblaze B2 bucket.

1.  **Create a `.env` file** by copying the example:
    ```sh
    cp .env.example .env
    ```

2.  **Edit the `.env` file** and add your B2 credentials:
    ```
    # Backblaze B2 Credentials
    B2_KEY_ID="YOUR_B2_KEY_ID"
    B2_APPLICATION_KEY="YOUR_B2_APPLICATION_KEY"
    B2_BUCKET_NAME="your-b2-bucket-name"
    ```

## How to Run a Preprocessor

To process a dataset, you first need to download its raw data and then run the preprocessor script.

For example, to process the `estonia_2023` dataset:

1.  **Run the downloader:**
    ```sh
    python datasets/estonia_2023/estonia_2023_downloader.py
    ```
    This will download `estonia_2023.csv` into a prefixed file in the same directory.

2.  **Run the preprocessor:**
    ```sh
    python datasets/estonia_2023/estonia_2023_preprocessor.py
    ```
    This script will read the downloaded file, process it, and if successful, generate `ingest_api_consumption_output.json` and `ingest_api_generation_output.json` in the `datasets/estonia_2023` directory.

## How to Add a New Dataset

The framework is designed to be easily extensible. Follow these steps to add a new dataset called `my_new_dataset`.

1.  **Create a New Directory:**
    Create a new folder inside the `datasets` directory: `datasets/my_new_dataset`.

2.  **Use the Template:**
    Copy the files from `datasets/template/` into your new directory:
    -   `template_downloader.py` -> `my_new_dataset_downloader.py`
    -   `template_preprocessor.py` -> `my_new_dataset_preprocessor.py`
    -   `README.md`

3.  **Implement the Downloader (`my_new_dataset_downloader.py`):**
    -   Edit the `B2_FOLDER` variable to match the folder name in the B2 bucket.
    -   Update the `FILES_TO_DOWNLOAD` list with the source and destination filenames for your dataset.

4.  **Implement the Preprocessor (`my_new_dataset_preprocessor.py`):**
    -   Rename the class from `TemplatePreprocessor` to `MyNewDatasetPreprocessor`.
    -   Update the `SOURCE_FILENAMES`, `HOUSEHOLD_ID`, and output JSON name constants.
    -   Implement the data loading and transformation logic inside the `process_consumption_data()` and `process_generation_data()` methods. This is where you will use libraries like Pandas to read, clean, and structure the data into the required format.
    -   Ensure the final output is a JSON string matching the ingest API schema.

5.  **Update the README:**
    Fill out the `datasets/my_new_dataset/README.md` with comprehensive information about the dataset, including its source, characteristics, and any specific processing steps you implemented.

6.  **Run and Verify:**
    Execute your new downloader and preprocessor scripts as described in the [How to Run a Preprocessor](#how-to-run-a-preprocessor) section to generate and validate the final JSON files.

## Available Datasets

-   **Estonia 2023**: High-resolution (10-second) load and PV generation data for a single residential dwelling in Tallinn, Estonia for the year 2023.
-   **Lower Saxony**: 15-minute resolution data for multiple households in Lower Saxony, Germany, from 2018-2020. Includes homes with and without PV systems and heat pumps.