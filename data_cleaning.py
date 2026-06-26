import pandas as pd
import logging
import os

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def clean_data(input_file, output_file):
    logging.info(f"Loading raw data from {input_file}...")
    
    if not os.path.exists(input_file):
        logging.error(f"Input file {input_file} not found.")
        return
        
    df = pd.read_csv(input_file)
    initial_count = len(df)
    logging.info(f"Loaded {initial_count} records.")

    # 1. Drop records lacking critical geographic keys (State/LGA)
    # Using 'admin1' as State and 'admin2' as LGA
    df = df.dropna(subset=['admin1', 'admin2'])
    logging.info(f"Dropped {initial_count - len(df)} records due to missing geographic keys.")

    # 2. Cast 'fatalities' to integer types & 'event_date' to Datetime
    df['fatalities'] = pd.to_numeric(df['fatalities'], errors='coerce').fillna(0).astype(int)
    df['event_date'] = pd.to_datetime(df['event_date'], errors='coerce')
    
    # 3. Group messy local names into standardized Nigerian States
    df['admin1'] = df['admin1'].str.strip().str.title()
    df['admin2'] = df['admin2'].str.strip().str.title()
    
    # 4. Calculate a derived column: 'Month_Year'
    df['Month_Year'] = df['event_date'].dt.to_period('M')

    # Ensure no rows were dropped during datetime conversion if event_date was corrupted
    df = df.dropna(subset=['event_date'])
    logging.info(f"Dataset has {len(df)} records after cleaning.")

    # Aggregation & Analysis Matrix
    logging.info("--- Aggregation & Analysis Matrix ---")

    # Group by State -> Total Incidents & Fatalities
    state_agg = df.groupby('admin1').agg(
        Total_Incidents=('data_id', 'count'),
        Total_Fatalities=('fatalities', 'sum')
    ).sort_values(by='Total_Incidents', ascending=False)
    logging.info("\nTop 5 States by Incidents:\n" + state_agg.head(5).to_string())

    # Group by Month -> Chronological Timeline Trends
    month_agg = df.groupby('Month_Year').agg(
        Total_Incidents=('data_id', 'count')
    ).sort_index()
    logging.info("\nChronological Timeline Trends (First 5 Months):\n" + month_agg.head(5).to_string())

    # Group by Event Type -> Calculate Casualty-to-Incident Ratio
    event_agg = df.groupby('event_type').agg(
        Total_Incidents=('data_id', 'count'),
        Total_Fatalities=('fatalities', 'sum')
    )
    event_agg['Casualty_to_Incident_Ratio'] = event_agg['Total_Fatalities'] / event_agg['Total_Incidents']
    event_agg = event_agg.sort_values(by='Casualty_to_Incident_Ratio', ascending=False)
    logging.info("\nEvent Types by Casualty-to-Incident Ratio:\n" + event_agg.to_string())

    # Save cleaned data
    df.to_csv(output_file, index=False)
    logging.info(f"Cleaned data saved to {output_file}")

if __name__ == "__main__":
    raw_input_file = "raw_data.csv"
    clean_output_file = "processed_data.csv"
    
    clean_data(raw_input_file, clean_output_file)
