# Campus Energy Dashboard - Implementation Guide

## Complete Assignment Solution

This document provides a comprehensive guide to implementing all 5 tasks of the Campus Energy-Use Dashboard capstone project.

---

## TASK 1: Data Ingestion and Validation

### Objective
Automatically read multiple CSV files from a `/data/` directory and combine them into one clean DataFrame with comprehensive error handling.

### Implementation Strategy

```python
from pathlib import Path
import pandas as pd
import logging

class DataIngestion:
    def __init__(self, data_dir):
        self.data_dir = Path(data_dir)
        self.df_combined = pd.DataFrame()
        self.invalid_files = []
        
    def load_csv_files(self):
        """Load all CSV files with error handling"""
        dfs = []
        
        # Loop through all CSV files
        for csv_file in self.data_dir.glob('*.csv'):
            try:
                # Read with error handling
                df = pd.read_csv(csv_file, on_bad_lines='skip')
                
                # Validate required columns
                if 'timestamp' not in df.columns or 'kwh' not in df.columns:
                    raise ValueError("Missing required columns")
                
                # Add metadata
                df['building'] = csv_file.stem
                
                # Clean data
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                df = df.dropna(subset=['timestamp'])
                df = df[df['kwh'] >= 0]
                
                dfs.append(df)
                
            except FileNotFoundError:
                self.invalid_files.append(csv_file.name)
            except Exception as e:
                self.invalid_files.append(csv_file.name)
        
        # Combine all DataFrames
        if dfs:
            self.df_combined = pd.concat(dfs, ignore_index=True)
        
        return self.df_combined
```

### Key Points
- Use `pathlib.Path.glob('*.csv')` to discover files
- Implement try-except blocks for FileNotFoundError
- Use `on_bad_lines='skip'` parameter in pd.read_csv()
- Add building metadata from filename
- Convert timestamp to datetime type
- Filter out invalid records (NaN timestamps, negative kWh)
- Log all operations and errors

### Expected Outputs
- Single merged DataFrame with all data
- List of invalid files for logging
- Validation report with success/failure counts

---

## TASK 2: Core Aggregation Logic

### Objective
Write reusable functions to calculate statistics at daily, weekly, and building levels using `.groupby()` and `.resample()`.

### Implementation Strategy

```python
class AggregationLogic:
    def __init__(self, df):
        self.df = df.copy()
    
    def calculate_daily_totals(self):
        """Sum consumption by day and building"""
        self.df['date'] = self.df['timestamp'].dt.date
        daily = self.df.groupby(['date', 'building'])['kwh'].sum().reset_index()
        daily['date'] = pd.to_datetime(daily['date'])
        return daily
    
    def calculate_weekly_aggregates(self):
        """Calculate weekly stats: sum, mean, min, max"""
        self.df['week'] = self.df['timestamp'].dt.isocalendar().week
        self.df['year'] = self.df['timestamp'].dt.isocalendar().year
        weekly = self.df.groupby(['year', 'week', 'building'])['kwh'].agg([
            'sum', 'mean', 'min', 'max'
        ]).reset_index()
        return weekly
    
    def building_wise_summary(self):
        """Generate per-building statistics dictionary"""
        summary = {}
        for building in self.df['building'].unique():
            data = self.df[self.df['building'] == building]['kwh']
            summary[building] = {
                'total': data.sum(),
                'mean': data.mean(),
                'median': data.median(),
                'max': data.max(),
                'min': data.min(),
                'std': data.std()
            }
        return summary
```

### Key Techniques
- Use `.groupby()` for categorical aggregation
- Use `.resample()` for time-based aggregation
- Store results in DataFrames and dictionaries
- Calculate multiple statistics in one operation using `.agg()`
- Use `.dt` accessor for datetime operations

### Expected Outputs
- DataFrame: Daily totals (date, building, kwh)
- DataFrame: Weekly aggregates (year, week, building, sum, mean, min, max)
- Dictionary: Building summaries with statistics

---

## TASK 3: Object-Oriented Modeling

### Objective
Design and implement classes to model the real-world system in a scalable, reusable manner.

### Implementation Strategy

```python
class MeterReading:
    """Represents a single energy reading"""
    def __init__(self, timestamp, kwh):
        self.timestamp = timestamp
        self.kwh = kwh

class Building:
    """Represents a campus building"""
    def __init__(self, name):
        self.name = name
        self.meter_readings = []
    
    def add_reading(self, reading):
        """Add individual reading"""
        self.meter_readings.append(reading)
    
    def add_readings_from_dataframe(self, df):
        """Bulk add from DataFrame"""
        for _, row in df.iterrows():
            reading = MeterReading(row['timestamp'], row['kwh'])
            self.add_reading(reading)
    
    def calculate_total_consumption(self):
        """Sum all readings"""
        return sum(r.kwh for r in self.meter_readings)
    
    def calculate_average_consumption(self):
        """Mean consumption"""
        if not self.meter_readings:
            return 0
        return self.calculate_total_consumption() / len(self.meter_readings)
    
    def get_peak_consumption(self):
        """Find peak reading"""
        if not self.meter_readings:
            return None, 0
        peak = max(self.meter_readings, key=lambda x: x.kwh)
        return peak, peak.kwh
    
    def generate_report(self):
        """Create building summary"""
        total = self.calculate_total_consumption()
        avg = self.calculate_average_consumption()
        peak, peak_kwh = self.get_peak_consumption()
        
        report = f"Building: {self.name}\n"
        report += f"Total: {total:.2f} kWh\n"
        report += f"Average: {avg:.2f} kWh\n"
        report += f"Peak: {peak_kwh:.2f} kWh\n"
        return report

class BuildingManager:
    """Manages multiple buildings"""
    def __init__(self):
        self.buildings = {}
    
    def add_building(self, building):
        """Register building"""
        self.buildings[building.name] = building
    
    def calculate_campus_consumption(self):
        """Total across all buildings"""
        return sum(b.calculate_total_consumption() 
                  for b in self.buildings.values())
    
    def get_highest_consuming_building(self):
        """Find top consumer"""
        if not self.buildings:
            return None, 0
        highest = max(self.buildings.values(),
                     key=lambda b: b.calculate_total_consumption())
        return highest, highest.calculate_total_consumption()
```

### Design Principles
- **Single Responsibility**: Each class has one purpose
- **Encapsulation**: Data and methods together
- **Composition**: BuildingManager contains Buildings
- **Reusability**: Methods can be called multiple times
- **Documentation**: Clear docstrings for all methods

### Expected Outputs
- Building instances with aggregated data
- Methods for querying and reporting
- Manager class for batch operations

---

## TASK 4: Visualization with Matplotlib

### Objective
Create a multi-panel dashboard with 4 different chart types, all in one figure.

### Implementation Strategy

```python
import matplotlib.pyplot as plt

class EnergyDashboard:
    def __init__(self, daily_df, weekly_df, building_summary):
        self.daily_df = daily_df
        self.weekly_df = weekly_df
        self.building_summary = building_summary
    
    def create_dashboard(self, output_path='dashboard.png'):
        """Create 4-chart dashboard"""
        fig, axes = plt.subplots(2, 2, figsize=(16, 12))
        fig.suptitle('Campus Energy Dashboard', fontsize=18)
        
        # Chart 1: Trend Line
        ax1 = axes[0, 0]
        for building in self.daily_df['building'].unique():
            data = self.daily_df[self.daily_df['building'] == building]
            ax1.plot(data['date'], data['kwh'], label=building, marker='o')
        ax1.set_title('Daily Consumption Trend')
        ax1.set_xlabel('Date')
        ax1.set_ylabel('kWh')
        ax1.legend()
        ax1.grid(True, alpha=0.3)
        
        # Chart 2: Bar Chart
        ax2 = axes[0, 1]
        buildings = list(self.building_summary.keys())
        means = [self.building_summary[b]['mean'] for b in buildings]
        ax2.bar(buildings, means, color='steelblue')
        ax2.set_title('Average Weekly Usage')
        ax2.set_ylabel('kWh')
        ax2.tick_params(axis='x', rotation=45)
        
        # Chart 3: Scatter Plot
        ax3 = axes[1, 0]
        buildings = list(self.building_summary.keys())
        maxs = [self.building_summary[b]['max'] for b in buildings]
        ax3.scatter(buildings, maxs, s=300, alpha=0.6)
        ax3.set_title('Peak Hour Consumption')
        ax3.set_ylabel('kWh')
        ax3.tick_params(axis='x', rotation=45)
        
        # Chart 4: Pie Chart
        ax4 = axes[1, 1]
        totals = [self.building_summary[b]['total'] for b in buildings]
        ax4.pie(totals, labels=buildings, autopct='%1.1f%%')
        ax4.set_title('Energy Distribution')
        
        plt.tight_layout()
        plt.savefig(output_path, dpi=300)
        plt.close()
```

### Visualization Best Practices
- Use `plt.subplots()` for multiple charts
- Add descriptive titles and labels
- Use colors and markers for clarity
- Include legends where needed
- Rotate x-axis labels if needed
- Set grid transparency for readability
- Save at high DPI (300) for quality
- Add value labels on bars/pie slices

### Expected Outputs
- Single PNG file with 4 charts
- Professional appearance suitable for reports
- Clear legends and axis labels

---

## TASK 5: Persistence and Executive Summary

### Objective
Export cleaned data, statistics, and generate a concise written report.

### Implementation Strategy

```python
class ReportGenerator:
    def __init__(self, df_combined, building_summary, building_manager, output_dir):
        self.df_combined = df_combined
        self.building_summary = building_summary
        self.building_manager = building_manager
        self.output_dir = Path(output_dir)
    
    def export_cleaned_data(self):
        """Export processed DataFrame"""
        path = self.output_dir / 'cleaned_energy_data.csv'
        self.df_combined.to_csv(path, index=False)
        return path
    
    def export_building_summary(self):
        """Export statistics to CSV"""
        path = self.output_dir / 'building_summary.csv'
        data = []
        for building, stats in self.building_summary.items():
            data.append({
                'Building': building,
                'Total (kWh)': round(stats['total'], 2),
                'Mean (kWh)': round(stats['mean'], 2),
                'Max (kWh)': round(stats['max'], 2),
                'Min (kWh)': round(stats['min'], 2)
            })
        df = pd.DataFrame(data)
        df.to_csv(path, index=False)
        return path
    
    def generate_summary_report(self):
        """Generate executive summary"""
        path = self.output_dir / 'summary.txt'
        
        total = self.building_manager.calculate_campus_consumption()
        highest, highest_kwh = self.building_manager.get_highest_consuming_building()
        
        report = f"""
{'='*70}
CAMPUS ENERGY REPORT
{'='*70}
Total Consumption: {total:,.2f} kWh
Number of Buildings: {len(self.building_summary)}
Highest Consumer: {highest.name} ({highest_kwh:,.2f} kWh)

Building-wise Breakdown:
"""
        for building, stats in self.building_summary.items():
            pct = (stats['total'] / total) * 100
            report += f"\n{building}: {stats['total']:,.2f} kWh ({pct:.1f}%)"
        
        with open(path, 'w') as f:
            f.write(report)
        
        print(report)  # Also to console
        return path
```

### Report Content Guidelines
- Total campus consumption in kWh
- Building count and breakdown
- Highest-consuming building with percentage
- Peak load time and value
- Weekly/daily trends if applicable
- Recommendations for energy saving

### Expected Outputs
- `cleaned_energy_data.csv` - All processed records
- `building_summary.csv` - Statistics table
- `summary.txt` - Executive report with insights

---

## Complete Workflow Integration

### Main Execution Flow

```python
def main():
    # Task 1: Load & validate data
    ingestion = DataIngestion('data')
    df_combined = ingestion.load_csv_files()
    
    # Task 2: Aggregate statistics
    aggregation = AggregationLogic(df_combined)
    daily, weekly, building_summary = aggregation.get_all_aggregations()
    
    # Task 3: Create OOP models
    building_manager = BuildingManager()
    for building_name in df_combined['building'].unique():
        building_data = df_combined[df_combined['building'] == building_name]
        building_manager.create_building_from_dataframe(building_name, building_data)
    
    # Task 4: Generate visualizations
    dashboard = EnergyDashboard(daily, weekly, building_summary)
    dashboard.create_dashboard('output/dashboard.png')
    
    # Task 5: Export reports
    report_gen = ReportGenerator(df_combined, building_summary, 
                                 building_manager, 'output')
    report_gen.export_cleaned_data()
    report_gen.export_building_summary()
    report_gen.generate_summary_report()

if __name__ == '__main__':
    main()
```

---

## Testing Checklist

### Data Ingestion (Task 1)
- [ ] CSV files are discovered automatically
- [ ] Multiple buildings are loaded
- [ ] Corrupted rows are handled gracefully
- [ ] Building names are added as metadata
- [ ] Timestamps are converted to datetime
- [ ] Validation report is generated

### Aggregation (Task 2)
- [ ] Daily totals are calculated correctly
- [ ] Weekly aggregates include sum, mean, min, max
- [ ] Building summaries are complete
- [ ] Results are stored in appropriate structures

### OOP Design (Task 3)
- [ ] MeterReading objects store timestamp and kwh
- [ ] Building class has all required methods
- [ ] BuildingManager handles multiple buildings
- [ ] Methods return correct types (float, int, dict, str)

### Visualization (Task 4)
- [ ] Dashboard has 4 distinct charts
- [ ] Trend line shows consumption over time
- [ ] Bar chart compares buildings
- [ ] Scatter plot shows peaks
- [ ] Pie chart shows distribution
- [ ] All charts have titles and labels
- [ ] PNG file is created at specified path

### Reporting (Task 5)
- [ ] cleaned_energy_data.csv is created
- [ ] building_summary.csv is created
- [ ] summary.txt is created
- [ ] Reports contain accurate statistics
- [ ] Summary is printed to console

---

## Common Pitfalls to Avoid

1. **Missing Exception Handling**: Always wrap file operations in try-except
2. **Hard-coded Paths**: Use pathlib.Path for cross-platform compatibility
3. **Type Conversion Issues**: Ensure timestamp strings are converted to datetime
4. **Empty DataFrames**: Check for empty data before calculations
5. **Duplicate Data**: Use `pd.concat()` correctly to avoid duplication
6. **Chart Overlapping**: Use `plt.tight_layout()` to prevent overlap
7. **Index Issues**: Reset index after filtering with `.reset_index()`
8. **Missing Logging**: Add logging at key points for debugging

---

## Submission Checklist

Before submitting your GitHub repository:

- [ ] **Code Quality**
  - [ ] All code is properly commented
  - [ ] Functions have docstrings
  - [ ] Class structure is clean and logical
  - [ ] No hardcoded values (except config constants)
  - [ ] DRY principle followed (no repeated code)

- [ ] **Functionality**
  - [ ] All 5 tasks are implemented
  - [ ] No runtime errors
  - [ ] Handles edge cases gracefully
  - [ ] Works with different datasets

- [ ] **Documentation**
  - [ ] README.md explains objectives
  - [ ] README.md documents methodology
  - [ ] Code includes inline comments
  - [ ] Functions have docstrings

- [ ] **Repository**
  - [ ] Named properly: campus-energy-dashboard-YourName
  - [ ] Contains campus_energy_dashboard.py
  - [ ] Contains sample data in /data/
  - [ ] Contains outputs in /output/
  - [ ] Contains README.md
  - [ ] Contains .gitignore
  - [ ] All files are committed

- [ ] **Outputs**
  - [ ] dashboard.png is present
  - [ ] cleaned_energy_data.csv is valid
  - [ ] building_summary.csv is valid
  - [ ] summary.txt contains insights
  - [ ] Logs show successful execution

---

## Expected Grading Rubric Alignment

Your implementation addresses each criterion:

| Criterion | Weight | How Your Code Addresses It |
|-----------|--------|---------------------------|
| Data Ingestion | 20% | DataIngestion class with try-except, pathlib |
| Aggregation Logic | 20% | AggregationLogic with groupby, resample |
| OOP Design | 20% | 3 classes with methods and inheritance |
| Visualization | 20% | EnergyDashboard with 4-panel subplot |
| Persistence & Report | 10% | ReportGenerator exporting CSV and TXT |
| Code Quality | 10% | Comments, docstrings, clean structure |

---

Good luck with your submission! 🎓📊

