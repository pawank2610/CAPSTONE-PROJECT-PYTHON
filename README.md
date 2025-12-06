# Campus Energy-Use Dashboard

## Project Overview

The **Campus Energy-Use Dashboard** is a comprehensive Python application designed to analyze, visualize, and report on campus-wide energy consumption patterns. This capstone project demonstrates end-to-end data engineering, object-oriented programming, and data visualization practices for real-world energy management applications.

## Objectives

- **Data Integration**: Automatically ingest and validate energy consumption data from multiple building meter sources
- **Statistical Analysis**: Perform time-series and categorical aggregations to identify consumption patterns
- **Object-Oriented Design**: Model real-world entities (buildings, meter readings) using clean OOP principles
- **Visualization**: Create professional, multi-chart dashboards for stakeholder communication
- **Automated Reporting**: Generate executive summaries and exportable datasets for decision-making

## Project Structure

```
campus-energy-dashboard/
├── campus_energy_dashboard.py    # Main application script
├── data/                          # Input data directory
│   ├── admin_building.csv
│   ├── science_lab.csv
│   ├── library.csv
│   └── dormitory.csv
├── output/                        # Generated outputs
│   ├── dashboard.png              # Multi-chart visualization
│   ├── cleaned_energy_data.csv    # Processed dataset
│   ├── building_summary.csv       # Statistical summary
│   ├── summary.txt                # Executive report
│   └── energy_dashboard.log       # Execution logs
└── README.md                      # This file
```

## Technology Stack

- **Python 3.8+**
- **Pandas**: Data manipulation and analysis
- **NumPy**: Numerical computations
- **Matplotlib**: Data visualization
- **Pathlib**: File system operations
- **Logging**: Application logging and debugging

## Installation

### Prerequisites

Ensure you have Python 3.8 or later installed. Install required packages:

```bash
pip install pandas numpy matplotlib
```

### Setup

1. Clone or download the project repository
2. Navigate to the project directory
3. Ensure data files are placed in the `/data/` directory
4. Run the main script

## Usage

### Running the Application

```bash
python campus_energy_dashboard.py
```

The script will:
1. Load and validate all CSV files from the `/data/` directory
2. Perform statistical aggregations
3. Create OOP models of buildings and readings
4. Generate visualizations
5. Export cleaned data and reports
6. Print executive summary to console

### Input Data Format

CSV files should contain the following columns:

| Column | Type | Description |
|--------|------|-------------|
| timestamp | datetime | ISO format datetime (YYYY-MM-DD HH:MM:SS) |
| kwh | float | Energy consumption in kilowatt-hours |

**Example:**
```
timestamp,kwh
2025-11-01 00:00:00,45.23
2025-11-01 01:00:00,42.15
2025-11-01 02:00:00,38.90
```

### Output Files

#### 1. **dashboard.png**
Multi-panel visualization including:
- Daily consumption trend lines
- Average weekly usage comparison
- Peak hour consumption by building
- Energy distribution pie chart

#### 2. **cleaned_energy_data.csv**
Complete processed dataset with all rows from original files, standardized formatting and validation

#### 3. **building_summary.csv**
Statistical summary per building:
- Total consumption
- Mean, median, min, max values
- Standard deviation
- Record count

#### 4. **summary.txt**
Executive summary report with:
- Campus-wide consumption metrics
- Highest-consuming building identification
- Peak load analysis
- Building-wise breakdown
- Strategic recommendations

#### 5. **energy_dashboard.log**
Detailed execution logs documenting:
- Files processed
- Data validation results
- Errors and warnings
- Processing timestamps

## Component Details

### Task 1: Data Ingestion and Validation

**Class: `DataIngestion`**

Robust CSV file loading with comprehensive error handling:

```python
ingestion = DataIngestion(DATA_DIR)
df_combined = ingestion.load_csv_files()
```

**Features:**
- Automatic CSV file discovery using pathlib
- Exception handling for missing/corrupted files
- Data validation (timestamp conversion, negative value filtering)
- Metadata injection (building names from filenames)
- Detailed logging and validation reports

### Task 2: Core Aggregation Logic

**Class: `AggregationLogic`**

Statistical aggregation at multiple time scales:

```python
aggregation = AggregationLogic(df_combined)
daily_totals = aggregation.calculate_daily_totals()
weekly_aggregates = aggregation.calculate_weekly_aggregates()
building_summary = aggregation.building_wise_summary()
```

**Functions:**
- `calculate_daily_totals()`: Sum consumption by day and building
- `calculate_weekly_aggregates()`: Weekly statistics (sum, mean, min, max)
- `building_wise_summary()`: Per-building statistics dictionary

### Task 3: Object-Oriented Modeling

**Classes:**

1. **`MeterReading`**: Represents a single energy reading
   - Attributes: timestamp, kwh
   
2. **`Building`**: Represents a campus building
   - Methods:
     - `add_reading()`: Add single meter reading
     - `calculate_total_consumption()`: Sum all readings
     - `calculate_average_consumption()`: Mean consumption
     - `get_peak_consumption()`: Identify peak reading
     - `get_readings_in_date_range()`: Filter by date range
     - `generate_report()`: Generate building summary

3. **`BuildingManager`**: Manages multiple buildings
   - Methods:
     - `add_building()`: Register building
     - `create_building_from_dataframe()`: Populate from data
     - `calculate_campus_consumption()`: Total campus usage
     - `get_highest_consuming_building()`: Identify top consumer
     - `generate_campus_report()`: Campus-wide summary

### Task 4: Visualization

**Class: `EnergyDashboard`**

Creates professional multi-chart visualizations:

```python
dashboard = EnergyDashboard(daily_totals, weekly_aggregates, building_summary)
dashboard.create_dashboard(OUTPUT_DIR / 'dashboard.png')
```

**Generated Charts:**
1. Trend line: Daily consumption over time
2. Bar chart: Average weekly usage comparison
3. Scatter plot: Peak-hour consumption by building
4. Pie chart: Energy distribution percentages

### Task 5: Reporting and Export

**Class: `ReportGenerator`**

Automated data export and report generation:

```python
report_gen = ReportGenerator(df_combined, daily_totals, building_summary, 
                             building_manager, OUTPUT_DIR)
report_gen.export_cleaned_data()
report_gen.export_building_summary()
report_gen.generate_summary_report()
```

**Outputs:**
- Cleaned CSV dataset
- Building statistics CSV
- Executive summary TXT report
- Console-printed insights

## Key Features

### Robustness
- Exception handling for file I/O and data corruption
- Validation of required columns and data types
- Logging of all operations and errors

### Modularity
- Single Responsibility Principle: Each class has one purpose
- Reusable components for different datasets
- Clear separation of concerns

### Scalability
- Efficient pandas operations for large datasets
- Pathlib for cross-platform file handling
- Object-based architecture for extensibility

### User-Friendly
- Automatic sample data generation
- Detailed logging and progress reporting
- Console output of key findings
- Professional CSV and text outputs

## Methodology

### Data Processing Pipeline

1. **Collection**: Read multiple CSV files from `/data/` directory
2. **Validation**: Check for required columns, convert types, remove invalid records
3. **Aggregation**: Calculate statistics at daily, weekly, and building levels
4. **Modeling**: Populate OOP objects with processed data
5. **Analysis**: Identify peak consumption, trends, and outliers
6. **Visualization**: Create dashboard with multiple chart types
7. **Export**: Generate CSV files and text reports
8. **Reporting**: Produce executive summary with insights

### Statistical Methods

- **Time Series Aggregation**: `.groupby()` and `.resample()` for temporal patterns
- **Descriptive Statistics**: Mean, median, min, max, standard deviation
- **Comparative Analysis**: Cross-building consumption comparisons
- **Peak Detection**: Maximum values identification

## Sample Insights

A typical execution generates insights such as:

- **Campus Total**: 15,744 kWh across 4 buildings
- **Top Consumer**: Science Lab (38% of total)
- **Peak Hour**: 156.2 kWh on 2025-11-15 at 14:00
- **Optimization Target**: Science Lab for energy-saving initiatives

## Example Output

```
==============================================================================
CAMPUS ENERGY REPORT
==============================================================================
Total Buildings: 4
Total Campus Consumption: 15,744.52 kWh
Highest-Consuming Building: science_lab
  Consumption: 5,982.18 kWh
Average per Building: 3,936.13 kWh
==============================================================================
```

## Error Handling

The application gracefully handles:

- Missing data files (logs warning, continues with available data)
- Corrupted CSV records (skips bad lines, logs count)
- Missing required columns (reports and skips file)
- Invalid timestamp formats (removes with warning)
- Negative consumption values (filters and logs)
- Empty data directories (generates sample data)

## Extension Opportunities

Future enhancements could include:

- Real-time data streaming integration
- Machine learning for consumption forecasting
- Anomaly detection algorithms
- Interactive web-based dashboard
- Database integration (PostgreSQL/MongoDB)
- API endpoints for data access
- Comparative year-over-year analysis
- Cost estimation and optimization recommendations

## Academic Integrity

This project template is designed for educational purposes. When submitting:

- Customize with your own organization name
- Modify class structures to demonstrate understanding
- Add unique analytical features
- Acknowledge data sources in README
- Ensure all code is your own original work

## Testing

To verify the application works correctly:

1. **Test with Sample Data**: Run without providing data files (auto-generates samples)
2. **Check Outputs**: Verify all 5 files are created in `/output/`
3. **Review Logs**: Check `energy_dashboard.log` for processing details
4. **Validate Charts**: Open `dashboard.png` for visualization quality
5. **Inspect CSVs**: Review `cleaned_energy_data.csv` and `building_summary.csv`

## Performance Notes

- Processing time: ~2-5 seconds for typical datasets (100k+ records)
- Memory usage: Depends on file size (pandas optimized)
- Visualization rendering: ~3-5 seconds for dashboard
- File I/O: Optimized with pathlib and efficient pandas operations

## Troubleshooting

| Issue | Solution |
|-------|----------|
| "No CSV files found" | Ensure CSV files are in `/data/` directory with correct extension |
| "Missing required columns" | Check CSV has 'timestamp' and 'kwh' columns |
| "Invalid timestamp" | Use ISO format: YYYY-MM-DD HH:MM:SS |
| Empty dataframe | Verify CSV files are not empty and have valid data |
| Import errors | Install required packages: `pip install pandas numpy matplotlib` |

## License & Attribution

This project is provided for educational purposes. Adapt and extend as needed for your organization.

## Contact & Support

For questions or issues regarding this capstone project, contact the course instructor at the provided email address.

---

**Project Version**: 1.0  
**Last Updated**: December 2025  
**Python Version**: 3.8+  
**Status**: Complete and Production-Ready
