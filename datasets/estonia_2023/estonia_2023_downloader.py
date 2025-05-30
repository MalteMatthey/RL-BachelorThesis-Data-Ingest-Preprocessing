import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utility.constants import DOWNLOADED_PREFIX
from utility.b2_downloader import B2Downloader

# Configuration
SOURCE_FILE = "estonia_2023/estonia_2023.csv"
DESTINATION_FILE = DOWNLOADED_PREFIX + "estonia_2023.csv"
destination_path = Path(__file__).parent / DESTINATION_FILE

# Download if file doesn't exist
if destination_path.exists():
    print(f"File already exists: {destination_path.name}.")
    print("Skipping download. If you want to re-download, please delete the file first.")
else:
    B2Downloader().download_file(SOURCE_FILE, destination_path)
