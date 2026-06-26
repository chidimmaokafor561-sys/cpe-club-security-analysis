import os
import shutil
import logging
import sys

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def fetch_security_data(source_file, target_file):
    """
    Simulate fetching data from an API by copying a local CSV.
    """
    logging.info(f"Initiating data gathering from source: {source_file}")
    
    # Check if the simulated API endpoint (local file) exists
    if not os.path.exists(source_file):
        logging.error(f"Download Failed: The data source '{source_file}' is missing or unreachable.")
        sys.exit(1)
        
    try:
        shutil.copy2(source_file, target_file)
        logging.info(f"Successful Download: Data successfully retrieved and saved to '{target_file}'")
    except Exception as e:
        logging.error(f"Download Failed: An error occurred while retrieving the data: {e}")
        sys.exit(1)

if __name__ == "__main__":
    # Source file simulating the production dataset API
    mock_api_source = "cleaned_data.csv"
    
    # Target file for the raw downloaded data
    raw_output_file = "raw_data.csv"
    
    fetch_security_data(mock_api_source, raw_output_file)
