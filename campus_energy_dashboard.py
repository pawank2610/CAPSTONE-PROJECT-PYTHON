# Campus Energy-Use Dashboard
# End-to-End Energy Consumption Analysis and Visualization
# Complete Solution for All 5 Tasks

import os
import sys
import logging
from pathlib import Path
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.dates import DateFormatter
import warnings

warnings.filterwarnings('ignore')

# ============================================================================
# CONFIGURATION AND LOGGING SETUP
# ============================================================================

# Create output directory if it doesn't exist
OUTPUT_DIR = Path('output')
DATA_DIR = Path('data')
OUTPUT_DIR.mkdir(exist_ok=True)
DATA_DIR.mkdir(exist_ok=True)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(OUTPUT_DIR / 'energy_dashboard.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ============================================================================
# TASK 1: DATA INGESTION AND VALIDATION
# ============================================================================

class DataIngestion:
    """Handles reading and validating multiple CSV files with error handling."""
    
    def __init__(self, data_dir: Path = DATA_DIR):
        self.data_dir = data_dir
        self.df_combined = pd.DataFrame()
        self.invalid_files = []
        self.processed_files = []
    
    def load_csv_files(self) -> pd.DataFrame:
        """
        Load all CSV files from data directory with robust exception handling.
        
        Returns:
            pd.DataFrame: Combined DataFrame with all building data
        """
        logger.info(f"Starting data ingestion from {self.data_dir}")
        
        dfs = []
        
        try:
            # Check if data directory exists
            if not self.data_dir.exists():
                logger.warning(f"Data directory {self.data_dir} does not exist. Creating it.")
                self.data_dir.mkdir(exist_ok=True)
                return pd.DataFrame()
            
            # Loop through all CSV files
            csv_files = list(self.data_dir.glob('*.csv'))
            
            if not csv_files:
                logger.warning(f"No CSV files found in {self.data_dir}")
                return pd.DataFrame()
            
            for csv_file in csv_files:
                try:
                    logger.info(f"Processing file: {csv_file.name}")
                    
                    # Read CSV with error handling
                    df = pd.read_csv(csv_file, on_bad_lines='skip')
                    
                    # Validate required columns
                    if 'timestamp' not in df.columns or 'kwh' not in df.columns:
                        logger.error(f"Missing required columns in {csv_file.name}")
                        self.invalid_files.append(csv_file.name)
                        continue
                    
                    # Add metadata (building name from filename)
                    building_name = csv_file.stem.replace('_', ' ').title()
                    df['building'] = building_name
                    
                    # Convert timestamp to datetime
                    df['timestamp'] = pd.to_datetime(df['timestamp'], errors='coerce')
                    
                    # Remove rows with invalid timestamps or negative kwh
                    df = df.dropna(subset=['timestamp'])
                    df = df[df['kwh'] >= 0]
                    
                    dfs.append(df)
                    self.processed_files.append(csv_file.name)
                    logger.info(f"Successfully loaded {csv_file.name} ({len(df)} records)")
                    
                except FileNotFoundError:
                    logger.error(f"File not found: {csv_file}")
                    self.invalid_files.append(csv_file.name)
                except Exception as e:
                    logger.error(f"Error processing {csv_file.name}: {str(e)}")
                    self.invalid_files.append(csv_file.name)
        
        except Exception as e:
            logger.error(f"Critical error during data ingestion: {str(e)}")
            return pd.DataFrame()
        
        # Combine all DataFrames
        if dfs:
            self.df_combined = pd.concat(dfs, ignore_index=True)
            logger.info(f"Combined {len(dfs)} files with {len(self.df_combined)} total records")
        else:
            logger.warning("No valid data files were processed")
        
        return self.df_combined
    
    def get_validation_report(self) -> str:
        """Generate a validation report of the ingestion process."""
        report = f"\n{'='*60}\n"
        report += f"DATA INGESTION VALIDATION REPORT\n"
        report += f"{'='*60}\n"
        report += f"Processed Files: {len(self.processed_files)}\n"
        report += f"  {', '.join(self.processed_files)}\n"
        report += f"\nInvalid Files: {len(self.invalid_files)}\n"
        if self.invalid_files:
            report += f"  {', '.join(self.invalid_files)}\n"
        report += f"\nTotal Records Loaded: {len(self.df_combined)}\n"
        report += f"{'='*60}\n"
        return report


# ============================================================================
# TASK 2: CORE AGGREGATION LOGIC
# ============================================================================

class AggregationLogic:
    """Performs time-series and categorical aggregations on energy data."""
    
    def __init__(self, df: pd.DataFrame):
        self.df = df.copy()
        self.daily_totals = None
        self.weekly_aggregates = None
        self.building_summary = None
    
    def calculate_daily_totals(self) -> pd.DataFrame:
        """
        Calculate daily electricity totals for all buildings.
        
        Returns:
            pd.DataFrame: Daily aggregated data
        """
        self.df['date'] = self.df['timestamp'].dt.date
        self.daily_totals = self.df.groupby(['date', 'building'])['kwh'].sum().reset_index()
        self.daily_totals['date'] = pd.to_datetime(self.daily_totals['date'])
        logger.info(f"Calculated daily totals: {len(self.daily_totals)} records")
        return self.daily_totals
    
    def calculate_weekly_aggregates(self) -> pd.DataFrame:
        """
        Calculate weekly electricity aggregates for all buildings.
        
        Returns:
            pd.DataFrame: Weekly aggregated data
        """
        self.df['week'] = self.df['timestamp'].dt.isocalendar().week
        self.df['year'] = self.df['timestamp'].dt.isocalendar().year
        self.weekly_aggregates = self.df.groupby(['year', 'week', 'building'])['kwh'].agg([
            'sum', 'mean', 'min', 'max'
        ]).reset_index()
        logger.info(f"Calculated weekly aggregates: {len(self.weekly_aggregates)} records")
        return self.weekly_aggregates
    
    def building_wise_summary(self) -> Dict[str, Dict]:
        """
        Generate summary statistics for each building.
        
        Returns:
            Dict: Building-wise summary with statistics
        """
        self.building_summary = {}
        
        for building in self.df['building'].unique():
            building_data = self.df[self.df['building'] == building]['kwh']
            
            self.building_summary[building] = {
                'total_consumption': building_data.sum(),
                'mean_consumption': building_data.mean(),
                'median_consumption': building_data.median(),
                'max_consumption': building_data.max(),
                'min_consumption': building_data.min(),
                'std_deviation': building_data.std(),
                'record_count': len(building_data)
            }
        
        logger.info(f"Generated building-wise summary for {len(self.building_summary)} buildings")
        return self.building_summary
    
    def get_all_aggregations(self) -> Tuple[pd.DataFrame, pd.DataFrame, Dict]:
        """Calculate all aggregations at once."""
        self.calculate_daily_totals()
        self.calculate_weekly_aggregates()
        self.building_wise_summary()
        return self.daily_totals, self.weekly_aggregates, self.building_summary


# ============================================================================
# TASK 3: OBJECT-ORIENTED MODELING
# ============================================================================

class MeterReading:
    """Represents a single meter reading."""
    
    def __init__(self, timestamp: datetime, kwh: float):
        self.timestamp = timestamp
        self.kwh = kwh
    
    def __repr__(self):
        return f"MeterReading(timestamp={self.timestamp}, kwh={self.kwh})"


class Building:
    """Represents a campus building with energy consumption data."""
    
    def __init__(self, name: str):
        self.name = name
        self.meter_readings = []
    
    def add_reading(self, reading: MeterReading):
        """Add a single meter reading."""
        self.meter_readings.append(reading)
    
    def add_readings_from_dataframe(self, df: pd.DataFrame):
        """Load readings from a DataFrame."""
        for _, row in df.iterrows():
            reading = MeterReading(row['timestamp'], row['kwh'])
            self.add_reading(reading)
    
    def calculate_total_consumption(self) -> float:
        """Calculate total energy consumption."""
        return sum(reading.kwh for reading in self.meter_readings)
    
    def calculate_average_consumption(self) -> float:
        """Calculate average energy consumption."""
        if not self.meter_readings:
            return 0
        return self.calculate_total_consumption() / len(self.meter_readings)
    
    def get_peak_consumption(self) -> Tuple[MeterReading, float]:
        """Get the peak consumption reading."""
        if not self.meter_readings:
            return None, 0
        peak = max(self.meter_readings, key=lambda x: x.kwh)
        return peak, peak.kwh
    
    def get_readings_in_date_range(self, start_date: datetime, end_date: datetime) -> List[MeterReading]:
        """Get readings within a date range."""
        return [r for r in self.meter_readings if start_date <= r.timestamp <= end_date]
    
    def generate_report(self) -> str:
        """Generate a summary report for the building."""
        total = self.calculate_total_consumption()
        avg = self.calculate_average_consumption()
        peak, peak_kwh = self.get_peak_consumption()
        
        report = f"\n{'='*60}\n"
        report += f"BUILDING REPORT: {self.name}\n"
        report += f"{'='*60}\n"
        report += f"Total Readings: {len(self.meter_readings)}\n"
        report += f"Total Consumption: {total:,.2f} kWh\n"
        report += f"Average Consumption: {avg:,.2f} kWh\n"
        report += f"Peak Consumption: {peak_kwh:,.2f} kWh at {peak.timestamp}\n"
        report += f"{'='*60}\n"
        
        return report
    
    def __repr__(self):
        return f"Building(name={self.name}, readings={len(self.meter_readings)})"


class BuildingManager:
    """Manages multiple Building objects."""
    
    def __init__(self):
        self.buildings = {}
    
    def add_building(self, building: Building):
        """Add a building to the manager."""
        self.buildings[building.name] = building
    
    def create_building_from_dataframe(self, name: str, df: pd.DataFrame) -> Building:
        """Create a building and populate it with data from DataFrame."""
        building = Building(name)
        building.add_readings_from_dataframe(df)
        self.add_building(building)
        return building
    
    def get_building(self, name: str) -> Building:
        """Retrieve a building by name."""
        return self.buildings.get(name)
    
    def get_all_buildings(self) -> List[Building]:
        """Get all buildings."""
        return list(self.buildings.values())
    
    def calculate_campus_consumption(self) -> float:
        """Calculate total consumption across all buildings."""
        return sum(b.calculate_total_consumption() for b in self.buildings.values())
    
    def get_highest_consuming_building(self) -> Tuple[Building, float]:
        """Identify the building with highest consumption."""
        if not self.buildings:
            return None, 0
        highest = max(self.buildings.values(), 
                     key=lambda b: b.calculate_total_consumption())
        return highest, highest.calculate_total_consumption()
    
    def generate_campus_report(self) -> str:
        """Generate a comprehensive campus report."""
        total_consumption = self.calculate_campus_consumption()
        highest_building, highest_consumption = self.get_highest_consuming_building()
        
        report = f"\n{'='*60}\n"
        report += f"CAMPUS ENERGY REPORT\n"
        report += f"{'='*60}\n"
        report += f"Total Buildings: {len(self.buildings)}\n"
        report += f"Total Campus Consumption: {total_consumption:,.2f} kWh\n"
        report += f"Highest-Consuming Building: {highest_building.name}\n"
        report += f"  Consumption: {highest_consumption:,.2f} kWh\n"
        report += f"Average per Building: {total_consumption/len(self.buildings):,.2f} kWh\n"
        report += f"{'='*60}\n"
        
        return report


# ============================================================================
# TASK 4: VISUALIZATION WITH MATPLOTLIB
# ============================================================================

class EnergyDashboard:
    """Creates multi-chart energy consumption visualizations."""
    
    def __init__(self, daily_df: pd.DataFrame, weekly_df: pd.DataFrame, building_summary: Dict):
        self.daily_df = daily_df
        self.weekly_df = weekly_df
        self.building_summary = building_summary
        self.figure = None
    
    def create_dashboard(self, output_path: Path = OUTPUT_DIR / 'dashboard.png'):
        """Create a unified dashboard with multiple charts."""
        
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Campus Energy Consumption Dashboard', fontsize=18, fontweight='bold', y=0.995)
        
        # Chart 1: Trend Line - Daily Consumption Over Time
        ax1 = axes[0, 0]
        if not self.daily_df.empty:
            for building in self.daily_df['building'].unique():
                building_data = self.daily_df[self.daily_df['building'] == building]
                building_data = building_data.sort_values('date')
                ax1.plot(building_data['date'], building_data['kwh'], 
                        marker='o', label=building, linewidth=2, markersize=4)
            
            ax1.set_xlabel('Date', fontsize=11, fontweight='bold')
            ax1.set_ylabel('Energy Consumption (kWh)', fontsize=11, fontweight='bold')
            ax1.set_title('Daily Energy Consumption Trend', fontsize=12, fontweight='bold')
            ax1.legend(loc='best', fontsize=9)
            ax1.grid(True, alpha=0.3)
            ax1.tick_params(axis='x', rotation=45)
        
        # Chart 2: Bar Chart - Average Weekly Usage by Building
        ax2 = axes[0, 1]
        if self.building_summary:
            buildings = list(self.building_summary.keys())
            avg_consumption = [self.building_summary[b]['mean_consumption'] for b in buildings]
            
            bars = ax2.bar(buildings, avg_consumption, color='steelblue', edgecolor='black', linewidth=1.5)
            ax2.set_ylabel('Average Consumption (kWh)', fontsize=11, fontweight='bold')
            ax2.set_title('Average Weekly Usage by Building', fontsize=12, fontweight='bold')
            ax2.tick_params(axis='x', rotation=45)
            ax2.grid(True, alpha=0.3, axis='y')
            
            # Add value labels on bars
            for bar in bars:
                height = bar.get_height()
                ax2.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:,.0f}',
                        ha='center', va='bottom', fontsize=9)
        
        # Chart 3: Scatter Plot - Peak Hour Consumption vs Building
        ax3 = axes[1, 0]
        if self.building_summary:
            buildings = list(self.building_summary.keys())
            max_consumption = [self.building_summary[b]['max_consumption'] for b in buildings]
            colors = plt.cm.Set3(np.linspace(0, 1, len(buildings)))
            
            ax3.scatter(buildings, max_consumption, s=300, c=colors, alpha=0.6, edgecolor='black', linewidth=2)
            ax3.set_ylabel('Peak Consumption (kWh)', fontsize=11, fontweight='bold')
            ax3.set_title('Peak Hour Consumption by Building', fontsize=12, fontweight='bold')
            ax3.tick_params(axis='x', rotation=45)
            ax3.grid(True, alpha=0.3, axis='y')
        
        # Chart 4: Distribution - Total Consumption Share
        ax4 = axes[1, 1]
        if self.building_summary:
            buildings = list(self.building_summary.keys())
            total_consumption = [self.building_summary[b]['total_consumption'] for b in buildings]
            
            colors = plt.cm.Set2(np.linspace(0, 1, len(buildings)))
            wedges, texts, autotexts = ax4.pie(total_consumption, labels=buildings, autopct='%1.1f%%',
                                                 colors=colors, startangle=90, textprops={'fontsize': 9})
            ax4.set_title('Energy Consumption Distribution', fontsize=12, fontweight='bold')
            
            for autotext in autotexts:
                autotext.set_color('black')
                autotext.set_fontweight('bold')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        logger.info(f"Dashboard saved to {output_path}")
        plt.close()
        
        return output_path


# ============================================================================
# TASK 5: PERSISTENCE AND EXECUTIVE SUMMARY
# ============================================================================

class ReportGenerator:
    """Generates and exports analysis reports and data files."""
    
    def __init__(self, df_combined: pd.DataFrame, daily_df: pd.DataFrame, 
                 building_summary: Dict, building_manager: BuildingManager,
                 output_dir: Path = OUTPUT_DIR):
        self.df_combined = df_combined
        self.daily_df = daily_df
        self.building_summary = building_summary
        self.building_manager = building_manager
        self.output_dir = output_dir
        self.output_dir.mkdir(exist_ok=True)
    
    def export_cleaned_data(self, filename: str = 'cleaned_energy_data.csv'):
        """Export cleaned and processed data to CSV."""
        output_path = self.output_dir / filename
        self.df_combined.to_csv(output_path, index=False)
        logger.info(f"Cleaned data exported to {output_path}")
        return output_path
    
    def export_building_summary(self, filename: str = 'building_summary.csv'):
        """Export building summary statistics to CSV."""
        output_path = self.output_dir / filename
        
        summary_data = []
        for building, stats in self.building_summary.items():
            summary_data.append({
                'Building': building,
                'Total Consumption (kWh)': round(stats['total_consumption'], 2),
                'Mean Consumption (kWh)': round(stats['mean_consumption'], 2),
                'Median Consumption (kWh)': round(stats['median_consumption'], 2),
                'Max Consumption (kWh)': round(stats['max_consumption'], 2),
                'Min Consumption (kWh)': round(stats['min_consumption'], 2),
                'Std Deviation': round(stats['std_deviation'], 2),
                'Record Count': stats['record_count']
            })
        
        df_summary = pd.DataFrame(summary_data)
        df_summary.to_csv(output_path, index=False)
        logger.info(f"Building summary exported to {output_path}")
        return output_path
    
    def generate_summary_report(self, filename: str = 'summary.txt'):
        """Generate executive summary report."""
        output_path = self.output_dir / filename
        
        # Calculate key metrics
        total_consumption = self.building_manager.calculate_campus_consumption()
        highest_building, highest_consumption = self.building_manager.get_highest_consuming_building()
        
        if not self.daily_df.empty:
            peak_load_row = self.daily_df.loc[self.daily_df['kwh'].idxmax()]
            peak_load_time = peak_load_row['date']
            peak_load_value = peak_load_row['kwh']
        else:
            peak_load_time = "N/A"
            peak_load_value = 0
        
        # Calculate trends
        daily_avg = self.df_combined['kwh'].mean()
        
        report = f"""
{'='*70}
CAMPUS ENERGY CONSUMPTION - EXECUTIVE SUMMARY REPORT
{'='*70}
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

1. OVERALL CAMPUS METRICS
{'='*70}
Total Campus Consumption:     {total_consumption:>15,.2f} kWh
Number of Buildings:          {len(self.building_summary):>15}
Average Consumption per Building: {total_consumption/len(self.building_summary):>10,.2f} kWh
Average Reading Value:        {daily_avg:>15,.2f} kWh

2. HIGHEST-CONSUMING BUILDING
{'='*70}
Building Name:                {highest_building.name:>15}
Total Consumption:            {highest_consumption:>15,.2f} kWh
Percentage of Campus Total:   {(highest_consumption/total_consumption*100):>14.1f}%

3. PEAK LOAD ANALYSIS
{'='*70}
Peak Load Time:               {str(peak_load_time):>15}
Peak Load Value:              {peak_load_value:>15,.2f} kWh

4. BUILDING-WISE BREAKDOWN
{'='*70}
"""
        
        for building, stats in sorted(self.building_summary.items()):
            percentage = (stats['total_consumption'] / total_consumption) * 100
            report += f"\n{building}:\n"
            report += f"  Total: {stats['total_consumption']:>12,.2f} kWh ({percentage:>5.1f}%)\n"
            report += f"  Mean:  {stats['mean_consumption']:>12,.2f} kWh\n"
            report += f"  Max:   {stats['max_consumption']:>12,.2f} kWh\n"
            report += f"  Min:   {stats['min_consumption']:>12,.2f} kWh\n"
        
        report += f"\n{'='*70}\n"
        report += "KEY INSIGHTS & RECOMMENDATIONS\n"
        report += f"{'='*70}\n"
        report += f"1. {highest_building.name} is the highest energy consumer, accounting for \n"
        report += f"   {(highest_consumption/total_consumption*100):.1f}% of total campus consumption.\n"
        report += f"\n2. Focus energy-saving initiatives on {highest_building.name} for maximum impact.\n"
        report += f"\n3. Implement monitoring systems to track consumption patterns and identify\n"
        report += f"   anomalies in real-time.\n"
        report += f"\n4. Conduct a building audit of {highest_building.name} to identify efficiency\n"
        report += f"   improvement opportunities.\n"
        report += f"\n{'='*70}\n"
        
        with open(output_path, 'w') as f:
            f.write(report)
        
        logger.info(f"Summary report exported to {output_path}")
        
        # Also print to console
        print(report)
        
        return output_path


# ============================================================================
# SAMPLE DATA GENERATION
# ============================================================================

def generate_sample_data(num_days: int = 30, buildings: List[str] = None) -> Path:
    """Generate sample energy consumption data for testing."""
    
    if buildings is None:
        buildings = ['admin_building', 'science_lab', 'library', 'dormitory']
    
    data_dir = DATA_DIR
    data_dir.mkdir(exist_ok=True)
    
    np.random.seed(42)
    
    for building in buildings:
        records = []
        base_date = datetime.now() - timedelta(days=num_days)
        
        for day in range(num_days):
            current_date = base_date + timedelta(days=day)
            # Simulate 24 hourly readings per day
            for hour in range(24):
                timestamp = current_date.replace(hour=hour)
                # Realistic consumption pattern (higher during day)
                base_kwh = 50 + 30 * np.sin(hour * np.pi / 24)
                kwh = max(0, base_kwh + np.random.normal(0, 10))
                
                records.append({
                    'timestamp': timestamp,
                    'kwh': round(kwh, 2)
                })
        
        df = pd.DataFrame(records)
        csv_path = data_dir / f'{building}.csv'
        df.to_csv(csv_path, index=False)
        logger.info(f"Generated sample data for {building}: {csv_path}")
    
    return data_dir


# ============================================================================
# MAIN EXECUTION
# ============================================================================

def main():
    """Main execution function."""
    
    logger.info("="*70)
    logger.info("STARTING CAMPUS ENERGY DASHBOARD - CAPSTONE PROJECT")
    logger.info("="*70)
    
    # Check if data directory has files, if not generate sample data
    if not list(DATA_DIR.glob('*.csv')):
        logger.info("No data files found. Generating sample data...")
        generate_sample_data()
    
    # TASK 1: DATA INGESTION AND VALIDATION
    logger.info("\n>>> TASK 1: Data Ingestion and Validation")
    ingestion = DataIngestion(DATA_DIR)
    df_combined = ingestion.load_csv_files()
    
    if df_combined.empty:
        logger.error("No data loaded. Exiting.")
        return
    
    print(ingestion.get_validation_report())
    
    # TASK 2: CORE AGGREGATION LOGIC
    logger.info("\n>>> TASK 2: Core Aggregation Logic")
    aggregation = AggregationLogic(df_combined)
    daily_totals, weekly_aggregates, building_summary = aggregation.get_all_aggregations()
    
    # TASK 3: OBJECT-ORIENTED MODELING
    logger.info("\n>>> TASK 3: Object-Oriented Modeling")
    building_manager = BuildingManager()
    
    for building_name in df_combined['building'].unique():
        building_data = df_combined[df_combined['building'] == building_name]
        building_manager.create_building_from_dataframe(building_name, building_data)
    
    # Print building reports
    for building in building_manager.get_all_buildings():
        print(building.generate_report())
    
    print(building_manager.generate_campus_report())
    
    # TASK 4: VISUALIZATION
    logger.info("\n>>> TASK 4: Creating Visualizations")
    dashboard = EnergyDashboard(daily_totals, weekly_aggregates, building_summary)
    dashboard.create_dashboard(OUTPUT_DIR / 'dashboard.png')
    
    # TASK 5: PERSISTENCE AND REPORTS
    logger.info("\n>>> TASK 5: Exporting Data and Reports")
    report_gen = ReportGenerator(df_combined, daily_totals, building_summary, 
                                 building_manager, OUTPUT_DIR)
    report_gen.export_cleaned_data()
    report_gen.export_building_summary()
    report_gen.generate_summary_report()
    
    logger.info("\n" + "="*70)
    logger.info("CAMPUS ENERGY DASHBOARD - EXECUTION COMPLETED SUCCESSFULLY")
    logger.info(f"All outputs saved to: {OUTPUT_DIR}")
    logger.info("="*70)


if __name__ == '__main__':
    main()
