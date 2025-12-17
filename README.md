# Great Green Wall (GWW) Earth Observation Analysis

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Overview

This repository contains Earth Observation (EO) analysis tools and visualization scripts for monitoring vegetation dynamics and rainfall patterns across the **Great Green Wall (GGW)** initiative in West Africa. The project combines **Google Earth Engine (GEE)** processing with Python-based data visualization to analyze NDVI (Normalized Difference Vegetation Index) and precipitation data from 2000 to 2024.


## Project Structure

```
├── GEE_EO/
│   └── gww_eo_analysis.js        # Google Earth Engine script for data extraction
├── Ademola_NDVI_rainfall_analysis/
│   └── GWW analysis/
│       ├── combined_geojson.geojson          # Study site geometries
│       ├── monthly_mean_ndvi_2000_2010.csv   # NDVI data (2000-2010)
│       ├── monthly_mean_ndvi_2010_2024.csv   # NDVI data (2010-2024)
│       ├── monthly_sum_precipitation_*.csv   # Precipitation data
│       └── *.shp                              # Shapefile geometries
├── generate_all_visualizations.py  # Main Python visualization script
├── visualizations_output/          # Generated figures
│   ├── boxplots/                   # Monthly distribution boxplots
│   ├── combined/                   # Combined boxplot + time series
│   ├── continuous_timeseries/      # Long-term trend plots
│   ├── enhanced/                   # Heatmaps and anomaly plots
│   ├── scatter_regression/         # NDVI vs precipitation analysis
│   ├── timeseries/                 # Yearly time series (colored)
│   └── timeseries_confidence/      # Time series with confidence intervals
└── README.md
```

## Study Sites

The analysis covers **18 sites** across West Africa, including:

| Country | Study Sites |
|---------|-------------|
| **Benin** | Location 1, Location 2, Northern Benin Location 1 & 2, Water Reservoir (Location 1 & 2), Vegetation Trends Area (Forested Areas & Outside Forest) |
| **Burkina Faso** | Shifting Rainfall Pattern Area |
| **Ghana** | Location 1, Location 2 |
| **Niger** | Poor Vegetation Area (Location 1 & 2) |
| **Nigeria** | Dried Water Reservoir, Vegetation Trends Area (Location 1 & 2) |
| **Togo** | Location 1, Location 2 |

## Data Sources

### Satellite Imagery (via Google Earth Engine)

| Dataset | Source | Resolution | Variables |
|---------|--------|------------|-----------|
| **MODIS MOD13A2** | NASA LP DAAC | 1 km | NDVI, EVI |
| **MODIS MOD13Q1** | NASA LP DAAC | 250 m | NDVI, EVI |
| **CHIRPS Daily** | UCSB-CHG | 5.5 km | Precipitation |

### Temporal Coverage
- **Analysis Period**: 2000-2024
- **Temporal Resolution**: Monthly composites
- **Focus Period**: Post-2010 (plantation establishment period)

## Workflow

### 1. Google Earth Engine Data Extraction

The `GEE_EO/gww_eo_analysis.js` script:

1. **Loads parcel geometries** from GEE assets (`projects/ee-mafmonjaraz/assets/new_parcels_GWW`)
2. **Filters by plantation date** (focus on parcels established in 2010)
3. **Processes satellite imagery**:
   - Creates monthly/annual composites
   - Scales vegetation indices (MODIS NDVI/EVI uses scale factor of 10000)
   - Clips data to Areas of Interest (AOI)
4. **Generates time series charts** for regional mean values
5. **Exports data** as CSV for further analysis

**To run the GEE script:**
1. Access the code at: https://code.earthengine.google.com/2030392640d688385e44c6bc86f0c530
2. Ensure you have GEE access permissions
3. Run the script in the GEE Code Editor

### 2. Python Visualization

The `generate_all_visualizations.py` script processes the exported CSV data and generates comprehensive visualizations.

#### Visualization Types

| Type | Description |
|------|-------------|
| **Combined Plots** | Boxplot of monthly distributions + yearly time series |
| **Boxplots** | Monthly distribution of values (Jan-Dec) |
| **Time Series (Colored)** | Yearly patterns with blue→red color gradient (early→recent years) |
| **Time Series (Confidence)** | Mean seasonal pattern with 95% confidence intervals |
| **Continuous Time Series** | Full 2000-2024 trend with 12-month rolling average |
| **Heatmaps** | Year × Month matrix visualization |
| **Anomaly Plots** | Deviations from monthly climatological means |
| **Scatter Regression** | NDVI vs. precipitation relationships (monthly & annual) |

## Installation

### Requirements

```bash
pip install pandas matplotlib numpy seaborn scipy
```

### Python Dependencies

- `pandas` - Data manipulation and analysis
- `matplotlib` - Plotting library
- `numpy` - Numerical computing
- `seaborn` - Statistical visualization
- `scipy` - Scientific computing (for regression analysis)

## Usage

### Running the Visualization Script

```bash
python generate_all_visualizations.py
```

This will:
1. Load and combine NDVI data (2000-2010 + 2010-2024)
2. Load and combine precipitation data
3. Calculate global y-axis limits for consistent scaling
4. Generate **270 plots** (18 sites × 15 plot types)
5. Save all figures to `visualizations_output/`

### Output

The script generates organized output in subdirectories:

```
visualizations_output/
├── boxplots/                  # boxplot_{ndvi/precipitation}_{site}.png
├── combined/                  # combined_{ndvi/precipitation}_{site}.png
├── continuous_timeseries/     # continuous_{ndvi/precipitation}_{site}.png
├── enhanced/                  # heatmap_{type}_{site}.png, anomaly_{type}_{site}.png
├── scatter_regression/        # scatter_{site}.png
├── timeseries/                # timeseries_{ndvi/precipitation}_{site}.png
└── timeseries_confidence/     # timeseries_ci_{ndvi/precipitation}_{site}.png
```

## Key Findings

The visualizations enable analysis of:

- **Seasonal patterns**: Strong wet season (Jun-Sep) vegetation greening
- **Inter-annual variability**: Year-to-year fluctuations in NDVI and rainfall
- **Long-term trends**: Multi-decadal changes in vegetation condition
- **Climate-vegetation relationships**: Correlation between precipitation and NDVI
- **Anomaly detection**: Identification of drought/flood events

## Google Earth Engine Code

The GEE script (`gww_eo_analysis.js`) includes functions for:

- `createImageCollectionVI()` - Filter and scale vegetation index imagery
- `monthlyComposite()` - Create monthly image composites
- `annualComposite()` - Create annual image composites
- `createChartVI()` - Generate time series charts
- `createMultipleChartVI()` - Multi-region comparison charts

### Key GEE Parameters

```javascript
// Analysis period
var full_period = ['2010-01-01', '2024-12-31'];

// Full year season
var full_season = [1, 12];

// Composite type
var composite = 'monthly';

// Scale factors
var modis_scale = '10000';  // MODIS NDVI/EVI
var chirps_scale = '1';      // CHIRPS precipitation
```

## Authors & Acknowledgments

- **GEE Analysis**: Ademola (mafmonjaraz)
- **Visualization Scripts**: [Your name/team]
- **Data Processing**: Henrique, Ruben

### Contact

For GEE code access or permissions, contact the repository owner for access to:
- `projects/ee-mafmonjaraz/assets/new_parcels_GWW`

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Citation

If you use this code or data in your research, please cite:

```
[Citation information to be added]
```

## References

1. **MODIS Vegetation Indices**: Didan, K. (2021). MODIS/Terra Vegetation Indices 16-Day L3 Global 1km SIN Grid V061. NASA EOSDIS Land Processes DAAC.
2. **CHIRPS**: Funk, C., et al. (2015). The climate hazards infrared precipitation with stations—a new environmental record for monitoring extremes. Scientific Data, 2, 150066.
3. **Great Green Wall**: African Union. The Great Green Wall Initiative. https://www.greatgreenwall.org/
