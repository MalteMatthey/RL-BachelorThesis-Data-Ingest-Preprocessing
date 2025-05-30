import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from utility.constants import DOWNLOADED_PREFIX
from utility.b2_downloader import B2Downloader

# Configuration
SOURCE_FILE = "B2_FOLDER/YOUR_FILE.EXTENSION"  # Replace with the actual folder and file name in the B2 bucket
DESTINATION_FILE = DOWNLOADED_PREFIX + "YOUR_FILE_NAME.EXTENSION"  # Replace with the desired local file name. This will be downloaded to the current directory.
destination_path = Path(__file__).parent / DESTINATION_FILE

# Download if file doesn't exist
if destination_path.exists():
    print(f"File already exists: {destination_path.name}.")
    print("Skipping download. If you want to re-download, please delete the file first.")
else:
    B2Downloader().download_file(SOURCE_FILE, destination_path)
