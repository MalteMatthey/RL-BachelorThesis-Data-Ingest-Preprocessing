# Household Data API Datasets

This directory provides details for each dataset used in the Household Data API, including:

*   Meta-information from the data source.
*   Links to the original source and related research.
*   Download scripts for Backblaze B2 (requires credentials in a root `.env` file). Alternatively, direct download links from source are in each dataset's README.
*   Preprocessing scripts to align data with the Household Data API Ingest-Endpoint. API requests must be made manually (e.g., via Postman).

To add a new dataset, use the provided template: create a new folder containing a `README.md`, `dataset_name_downloader.py`, and `dataset_name_preprocessor.py`, each following the structure of the template.