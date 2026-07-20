import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

def generate_dashboard(input_file, output_file):
    logging.info(f"Loading data from {input_file}...")
    if not os.path.exists(input_file):
        logging.error(f"Input file {input_file} not found.")
        return

    df = pd.read_csv(input_file)
    
    # Set the style
    sns.set_theme(style="whitegrid")
    
    # Create the figure and axes
    fig, axes = plt.subplots(1, 3, figsize=(22, 6))
    fig.suptitle('Spatiotemporal Analysis of Insecurity in Nigeria', fontsize=20, fontweight='bold', y=1.05)
    
    # --- Panel 1: Regional Question ---
    logging.info("Generating Chart 1: Regional Question...")
    state_incidents = df['admin1'].value_counts().head(10)
    
    # Highlight Borno and Kaduna
    colors = ['#e74c3c' if state in ['Borno', 'Kaduna'] else '#3498db' for state in state_incidents.index]
    
    sns.barplot(x=state_incidents.values, y=state_incidents.index, ax=axes[0], palette=colors, hue=state_incidents.index, dodge=False, legend=False)
    axes[0].set_title('Top 10 States by Incident Frequency', fontsize=14, fontweight='bold')
    axes[0].set_xlabel('Number of Incidents', fontsize=12)
    axes[0].set_ylabel('State', fontsize=12)
    
    # --- Panel 2: Temporal Question ---
    logging.info("Generating Chart 2: Temporal Question...")
    # Group by month across all years
    monthly_casualties = df.groupby('month')['fatalities'].sum().reindex(range(1, 13), fill_value=0)
    
    sns.lineplot(x=monthly_casualties.index, y=monthly_casualties.values, ax=axes[1], marker='o', color='#e67e22', linewidth=2.5)
    axes[1].set_title('Seasonal Casualty Trends (Aggregated by Month)', fontsize=14, fontweight='bold')
    axes[1].set_xlabel('Month', fontsize=12)
    axes[1].set_ylabel('Total Casualties', fontsize=12)
    axes[1].set_xticks(range(1, 13))
    axes[1].set_xticklabels(['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'])
    axes[1].fill_between(monthly_casualties.index, monthly_casualties.values, color='#e67e22', alpha=0.1)
    
    # Highlight the Q1 spike
    axes[1].axvspan(1, 3, color='red', alpha=0.1, label='Q1 Peak (Jan-Mar)')
    axes[1].legend()

    # --- Panel 3: Severity Question ---
    logging.info("Generating Chart 3: Severity Question...")
    event_agg = df.groupby('event_type').agg(
        Total_Incidents=('data_id', 'count'),
        Total_Fatalities=('fatalities', 'sum')
    )
    event_agg['Casualty_to_Incident_Ratio'] = event_agg['Total_Fatalities'] / event_agg['Total_Incidents']
    event_agg = event_agg.sort_values(by='Casualty_to_Incident_Ratio', ascending=False)
    
    sns.barplot(x=event_agg['Casualty_to_Incident_Ratio'], y=event_agg.index, ax=axes[2], palette='viridis', hue=event_agg.index, dodge=False, legend=False)
    axes[2].set_title('Casualty-to-Incident Ratio by Event Type', fontsize=14, fontweight='bold')
    axes[2].set_xlabel('Average Casualties per Incident', fontsize=12)
    axes[2].set_ylabel('Event Type', fontsize=12)

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, bbox_inches='tight')
    logging.info(f"Dashboard successfully saved to {output_file}")

if __name__ == "__main__":
    input_file = "processed_data.csv"
    output_file = "security_dashboard.png"
    generate_dashboard(input_file, output_file)
