import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utility.constants import DOWNLOADED_PREFIX
from utility.b2_downloader import B2Downloader

# Configuration
# B2 folder path (without trailing slash)
B2_FOLDER = "lower_saxony"

# List of files to download from the B2 folder
FILES_TO_DOWNLOAD = [
    # Format: (source_filename, destination_filename)
    ("2018_data_15min.hdf5", DOWNLOADED_PREFIX + "2018_data_15min.hdf5"),
    ("2019_data_15min.hdf5", DOWNLOADED_PREFIX + "2019_data_15min.hdf5"),
    ("2020_data_15min.hdf5", DOWNLOADED_PREFIX + "2020_data_15min.hdf5")
]

### DO NOT EDIT BELOW THIS LINE ###
# Download files
downloader = B2Downloader()

for source_filename, destination_filename in FILES_TO_DOWNLOAD:
    source_path = f"{B2_FOLDER}/{source_filename}"
    destination_path = Path(__file__).parent / destination_filename
    
    if destination_path.exists():
        print(f"File already exists: {destination_path.name}.")
        print("Skipping download. If you want to re-download, please delete the file first.")
    else:
        print(f"Downloading {source_filename}...")
        downloader.download_file(source_path, destination_path)
        print(f"Downloaded: {destination_path.name}")