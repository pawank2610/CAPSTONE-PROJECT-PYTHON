# Campus Energy Dashboard - Quick Start Guide

## Getting Started in 5 Minutes

### Step 1: Install Dependencies
```bash
pip install pandas numpy matplotlib
```

### Step 2: Prepare Your Data

Create CSV files in a `data/` folder with this structure:

**data/admin_building.csv**
```
timestamp,kwh
2025-11-01 00:00:00,45.23
2025-11-01 01:00:00,42.15
2025-11-01 02:00:00,38.90
```

**data/science_lab.csv**
```
timestamp,kwh
2025-11-01 00:00:00,78.45
2025-11-01 01:00:00,72.30
2025-11-01 02:00:00,65.80
```

### Step 3: Run the Application

```bash
python campus_energy_dashboard.py
```

The script will automatically:
- Load all CSV files from `/data/`
- Validate and clean the data
- Create OOP models
- Generate visualizations
- Export reports and summaries

### Step 4: Review Outputs

Check the `/output/` folder for:
- `dashboard.png` - Visual charts
- `cleaned_energy_data.csv` - Processed data
- `building_summary.csv` - Statistics
- `summary.txt` - Executive report
- `energy_dashboard.log` - Execution logs

## Features at a Glance

✅ **Automatic Data Loading** - Discovers CSV files automatically
✅ **Error Handling** - Gracefully manages corrupted or missing data
✅ **Statistical Analysis** - Daily, weekly, and building-level aggregations
✅ **Object-Oriented Design** - Building and MeterReading classes
✅ **Professional Visualizations** - 4 different chart types
✅ **Automated Reports** - Executive summaries and CSV exports
✅ **Detailed Logging** - Track all operations

## No Data? No Problem!

The script can generate sample data automatically. Just run it without CSV files and it will create test data for you.

## Column Requirements

Your CSV files **must** have these columns:

| Column | Format | Example |
|--------|--------|---------|
| timestamp | YYYY-MM-DD HH:MM:SS | 2025-11-15 14:30:00 |
| kwh | decimal number | 125.45 |

## Common Issues & Solutions

**Issue**: "No CSV files found"
- **Fix**: Create `data/` folder and add CSV files with timestamp and kwh columns

**Issue**: "Missing required columns"
- **Fix**: Ensure columns are named exactly: `timestamp` and `kwh`

**Issue**: "Invalid timestamp"
- **Fix**: Use ISO format: YYYY-MM-DD HH:MM:SS

**Issue**: Import errors
- **Fix**: Run `pip install pandas numpy matplotlib`

## What Each Task Covers

| Task | Component | Output |
|------|-----------|--------|
| Task 1 | DataIngestion class | Merged DataFrame + logs |
| Task 2 | AggregationLogic class | Daily/weekly totals |
| Task 3 | Building/MeterReading classes | OOP models with methods |
| Task 4 | EnergyDashboard class | dashboard.png (4 charts) |
| Task 5 | ReportGenerator class | CSV + TXT files + logs |

## Sample Output Interpretation

```
Total Campus Consumption: 15,744.52 kWh
Highest-Consuming Building: Science Lab (38% of total)
Peak Load Time: 2025-11-15
Peak Load Value: 156.2 kWh
```

This tells you:
- The entire campus used 15,744.52 kWh over the period
- Science Lab is your biggest consumer (target for energy savings)
- Peak consumption occurred on Nov 15

## Tips for Best Results

1. **Use realistic time periods** - At least 7 days of data for meaningful trends
2. **Hourly readings work best** - Makes daily/weekly aggregations more interesting
3. **Multiple buildings** - Dashboard is more useful with 3+ buildings
4. **Consistent timestamps** - Helps identify patterns and anomalies

## Extending the Project

After completing the basic assignment, try:

1. Add **cost estimation** (multiply kWh by rate)
2. Add **anomaly detection** (flag unusual consumption)
3. Create **month-over-month comparison**
4. Build **consumption forecast** using linear regression
5. Add **web interface** with Flask/Django

## File Organization for GitHub

```
campus-energy-dashboard-YourName/
├── campus_energy_dashboard.py
├── README.md
├── QUICKSTART.md (this file)
├── data/
│   ├── admin_building.csv (sample)
│   ├── science_lab.csv (sample)
│   └── README.md (describe your data)
├── output/
│   ├── dashboard.png (example)
│   ├── building_summary.csv (example)
│   └── summary.txt (example)
└── .gitignore (exclude large CSV files if desired)
```

## Sample .gitignore

```
# Python
__pycache__/
*.py[cod]
*.egg-info/

# IDE
.vscode/
.idea/
*.swp

# Data and Output (optional - commit examples instead)
data/*.csv
output/
*.log

# OS
.DS_Store
Thumbs.db
```

## Running Tests

Test your implementation:

```bash
# Test 1: Auto-generate sample data
python campus_energy_dashboard.py
# Should create /data/ folder with 4 CSV files

# Test 2: Verify outputs
ls output/
# Should show: dashboard.png, cleaned_energy_data.csv, building_summary.csv, summary.txt

# Test 3: Check visualization
# Open output/dashboard.png in any image viewer

# Test 4: Review statistics
cat output/building_summary.csv
# Should show building statistics
```

## Performance Expectations

| Dataset Size | Execution Time | Memory |
|---|---|---|
| 1,000 records | <1 sec | <50 MB |
| 10,000 records | 1-2 sec | 50-100 MB |
| 100,000 records | 2-5 sec | 100-200 MB |
| 1,000,000 records | 10-20 sec | 200-500 MB |

## Evaluation Checklist

Before submitting, ensure:

- [ ] Task 1: DataIngestion class with exception handling
- [ ] Task 2: Aggregation functions (daily, weekly, building-wise)
- [ ] Task 3: Building, MeterReading, BuildingManager classes with methods
- [ ] Task 4: 4-chart dashboard visualization
- [ ] Task 5: CSV exports + TXT report generation
- [ ] Code is well-commented
- [ ] GitHub repo contains all files
- [ ] README explains your approach
- [ ] Sample data is included
- [ ] All outputs are generated correctly

## Need Help?

Check the comprehensive README.md for detailed documentation of each component.

---

**Happy analyzing!** 🏢⚡📊
