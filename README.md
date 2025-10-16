# Carbon Budget Controller

A simple app that turns your monthly activity data (electricity, fuels, freight) into CO₂e, compares it with a monthly carbon budget, and tells you where you missed and what to fix next month.

## Features

- **Data Processing**: Upload CSV files for activity data, emission factors, and budgets
- **CO₂e Calculations**: Automatic conversion of activity data to carbon emissions
- **Budget Tracking**: Variance analysis against monthly carbon targets
- **Visualizations**: Interactive charts and gauges for budget performance
- **Action Recommendations**: Specific reduction targets and quick win suggestions
- **PDF Reports**: One-page executive reports for monthly reviews

## Quick Start

1. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the Application**
   ```bash
   streamlit run app.py
   ```

3. **Upload Sample Data**
   - Use the sample CSV files in the `sample_data/` folder
   - Or create your own following the format examples shown in the app

## Data Format

### Activity Data (activity.csv)
```csv
month,site,source,amount,unit
2025-10,Plant A,electricity,12000,kWh
2025-10,Plant A,diesel,800,liter
2025-10,Network,freight_road,10000,tonne_km
```

### Emission Factors (emission_factors.csv)
```csv
source,unit,ef_kgco2e_per_unit
electricity,kWh,0.50
diesel,liter,2.68
freight_road,tonne_km,0.062
```

### Budget Data (budget.csv)
```csv
month,site,carbon_budget_tco2e
2025-10,Company,8.0
```

## Example Calculation

Based on the sample data:
- **Electricity**: 12,000 kWh × 0.50 kgCO₂e/kWh = 6.000 tCO₂e
- **Diesel**: 800 L × 2.68 kgCO₂e/L = 2.144 tCO₂e  
- **Road Freight**: 10,000 tonne-km × 0.062 kgCO₂e/tonne-km = 0.620 tCO₂e
- **Total**: 8.764 tCO₂e
- **Budget**: 8.000 tCO₂e
- **Variance**: +0.764 tCO₂e (unfavorable)

## Action Recommendations

The app provides specific reduction targets:
- **Electricity**: Reduce ~1,528 kWh next month
- **Diesel**: Optimize routes and vehicle efficiency
- **Freight**: Consider mode switching and consolidation

## File Structure

```
carbon-budget-controller/
├── app.py                 # Main Streamlit application
├── carbon_calculator.py   # Core calculation logic
├── pdf_report.py         # PDF report generation
├── requirements.txt      # Python dependencies
├── sample_data/          # Example CSV files
│   ├── activity.csv
│   ├── emission_factors.csv
│   └── budget.csv
└── README.md            # This file
```

## Usage

1. **Upload Data**: Use the sidebar to upload your three CSV files
2. **View Dashboard**: See executive summary with key metrics
3. **Analyze Performance**: Review budget gauge and variance analysis
4. **Identify Drivers**: Check top 5 emission sources
5. **Get Actions**: Review specific reduction recommendations
6. **Export Reports**: Download CSV data or generate PDF reports

## Technical Details

- **Backend**: Python with Pandas for data processing
- **Frontend**: Streamlit for rapid web interface
- **Visualizations**: Plotly for interactive charts
- **Reports**: ReportLab for PDF generation
- **Data Format**: CSV-based (upgradeable to database)

## Support

For questions or issues, check the data format requirements in the app interface or review the sample data files provided.
