"""
Comprehensive visualization script for West Africa NDVI and rainfall data.
Creates multiple types of visualizations for all sites:
1. Combined plots (boxplot + time series)
2. Individual boxplot figures
3. Individual time series with year coloring
4. Enhanced visualizations (heatmaps, anomalies, trends)
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import seaborn as sns
from pathlib import Path
import warnings

warnings.filterwarnings("ignore")

# Set style - white background with horizontal grid lines only
plt.rcParams["axes.facecolor"] = "white"
plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.grid"] = True
plt.rcParams["grid.alpha"] = 0.3
plt.rcParams["grid.linestyle"] = "-"
plt.rcParams["grid.linewidth"] = 0.5
plt.rcParams["axes.axisbelow"] = True

# Define paths
DATA_DIR = Path("Ademola_NDVI_rainfall_analysis/GWW analysis")
OUTPUT_DIR = Path("visualizations_output")
OUTPUT_DIR.mkdir(exist_ok=True)

# Create subdirectories for different plot types
(OUTPUT_DIR / "combined").mkdir(exist_ok=True)
(OUTPUT_DIR / "boxplots").mkdir(exist_ok=True)
(OUTPUT_DIR / "timeseries").mkdir(exist_ok=True)
(OUTPUT_DIR / "timeseries_confidence").mkdir(exist_ok=True)
(OUTPUT_DIR / "continuous_timeseries").mkdir(exist_ok=True)
(OUTPUT_DIR / "scatter_regression").mkdir(exist_ok=True)
(OUTPUT_DIR / "enhanced").mkdir(exist_ok=True)


def load_and_combine_data(var_type="ndvi"):
    """Load and combine 2000-2010 and 2010-2024 data files."""
    if var_type == "ndvi":
        file1 = DATA_DIR / "monthly_mean_ndvi_2000_2010.csv"
        file2 = DATA_DIR / "monthly_mean_ndvi_2010_2024.csv"
    else:  # precipitation
        file1 = DATA_DIR / "monthly_sum_precipitation_2000_2010.csv"
        file2 = DATA_DIR / "monthly_sum_precipitation_2010_2024..csv"

    # Read both files
    df1 = pd.read_csv(file1)
    df2 = pd.read_csv(file2)

    # Convert time column to datetime BEFORE combining
    df1["system:time_start"] = pd.to_datetime(df1["system:time_start"])
    df2["system:time_start"] = pd.to_datetime(df2["system:time_start"])

    # Remove the overlap from df1 (keep data from 2000 to end of 2009 only)
    # This avoids issues with duplicate dates when combining
    df1 = df1[df1["system:time_start"] < "2010-01-01"]

    # Combine them
    df_combined = pd.concat([df1, df2], ignore_index=True)

    # Sort by date
    df_combined = df_combined.sort_values("system:time_start").reset_index(drop=True)

    return df_combined


def get_month_num(date):
    """Extract month number from date."""
    return date.month


def get_year(date):
    """Extract year from date."""
    return date.year


def create_combined_plot(df, column_name, var_type="ndvi", ylim=None):
    """
    Create combined plot similar to the reference image:
    - Top: Monthly distribution boxplot
    - Bottom: Time series by year
    """
    # Prepare data
    df_plot = df[["system:time_start", column_name]].copy()
    df_plot["month"] = df_plot["system:time_start"].apply(get_month_num)
    df_plot["year"] = df_plot["system:time_start"].apply(get_year)

    # Set up figure with two subplots
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(14, 10))
    fig.suptitle(
        f'{"NDVI" if var_type == "ndvi" else "Monthly Precipitation"} Analysis ({df_plot["year"].min()}-{df_plot["year"].max()}) - {column_name}',
        fontsize=16,
        fontweight="bold",
        y=0.995,
    )

    # Top plot: Monthly distribution boxplot
    month_order = list(range(1, 13))
    month_names = [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ]

    # Prepare data for boxplot
    box_data = [df_plot[df_plot["month"] == m][column_name].values for m in month_order]

    # Create boxplot with custom colors
    bp = ax1.boxplot(
        box_data,
        positions=month_order,
        patch_artist=True,
        widths=0.6,
        showfliers=True,
        boxprops=dict(linewidth=1.5),
        medianprops=dict(color="black", linewidth=2),
        whiskerprops=dict(linewidth=1.5),
        capprops=dict(linewidth=1.5),
    )

    # Color boxes with gradient
    colors = plt.cm.viridis(np.linspace(0.2, 0.9, 12))
    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    ax1.set_xlabel("Month", fontsize=12, fontweight="bold")
    ax1.set_ylabel(
        "NDVI" if var_type == "ndvi" else "Rainfall (mm)",
        fontsize=12,
        fontweight="bold",
    )
    ax1.set_title(
        f'Monthly {"NDVI" if var_type == "ndvi" else "Precipitation"} Distribution ({df_plot["year"].min()}-{df_plot["year"].max()})',
        fontsize=13,
        pad=10,
    )
    ax1.set_xticks(month_order)
    ax1.set_xticklabels(month_names)
    ax1.grid(True, alpha=0.3, linestyle="-", axis="y")
    ax1.set_axisbelow(True)
    if ylim:
        ax1.set_ylim(ylim)

    # Bottom plot: Time series by year
    years = sorted(df_plot["year"].unique())

    for year in years:
        year_data = df_plot[df_plot["year"] == year].sort_values("month")
        ax2.plot(
            year_data["month"],
            year_data[column_name],
            marker="o",
            markersize=4,
            linewidth=1.5,
            alpha=0.6,
            label=str(year),
        )

    ax2.set_xlabel("Month", fontsize=12, fontweight="bold")
    ax2.set_ylabel(
        "NDVI" if var_type == "ndvi" else "Rainfall (mm)",
        fontsize=12,
        fontweight="bold",
    )
    ax2.set_title(
        f'Monthly {"NDVI" if var_type == "ndvi" else "Precipitation"} by Year ({df_plot["year"].min()}-{df_plot["year"].max()})',
        fontsize=13,
        pad=10,
    )
    ax2.set_xticks(month_order)
    ax2.set_xticklabels(month_names)
    ax2.grid(True, alpha=0.3, linestyle="-", axis="y")
    ax2.set_axisbelow(True)
    if ylim:
        ax2.set_ylim(ylim)

    plt.tight_layout()

    # Save figure
    safe_name = column_name.replace(" ", "_").replace("(", "").replace(")", "")
    filename = OUTPUT_DIR / "combined" / f"combined_{var_type}_{safe_name}.png"
    plt.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"    [OK] Saved combined plot: {filename}")


def create_boxplot_only(df, column_name, var_type="ndvi", ylim=None):
    """Create standalone boxplot figure."""
    df_plot = df[["system:time_start", column_name]].copy()
    df_plot["month"] = df_plot["system:time_start"].apply(get_month_num)
    df_plot["year"] = df_plot["system:time_start"].apply(get_year)

    fig, ax = plt.subplots(figsize=(14, 6))

    month_order = list(range(1, 13))
    month_names = [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ]

    box_data = [df_plot[df_plot["month"] == m][column_name].values for m in month_order]

    bp = ax.boxplot(
        box_data,
        positions=month_order,
        patch_artist=True,
        widths=0.6,
        showfliers=True,
        boxprops=dict(linewidth=1.5),
        medianprops=dict(color="black", linewidth=2),
        whiskerprops=dict(linewidth=1.5),
        capprops=dict(linewidth=1.5),
    )

    colors = plt.cm.viridis(np.linspace(0.2, 0.9, 12))
    for patch, color in zip(bp["boxes"], colors):
        patch.set_facecolor(color)
        patch.set_alpha(0.7)

    ax.set_xlabel("Month", fontsize=12, fontweight="bold")
    ax.set_ylabel(
        "NDVI" if var_type == "ndvi" else "Rainfall (mm)",
        fontsize=12,
        fontweight="bold",
    )
    ax.set_title(
        f'Monthly {"NDVI" if var_type == "ndvi" else "Precipitation"} Distribution ({df_plot["year"].min()}-{df_plot["year"].max()}) - {column_name}',
        fontsize=14,
        fontweight="bold",
        pad=15,
    )
    ax.set_xticks(month_order)
    ax.set_xticklabels(month_names)
    ax.grid(True, alpha=0.3, linestyle="-", axis="y")
    ax.set_axisbelow(True)
    if ylim:
        ax.set_ylim(ylim)

    plt.tight_layout()

    safe_name = column_name.replace(" ", "_").replace("(", "").replace(")", "")
    filename = OUTPUT_DIR / "boxplots" / f"boxplot_{var_type}_{safe_name}.png"
    plt.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"    [OK] Saved boxplot: {filename}")


def create_timeseries_colored(df, column_name, var_type="ndvi", ylim=None):
    """
    Create time series with years colored from blue to red.
    Color indicates time progression (blue=early years, red=recent years).
    """
    df_plot = df[["system:time_start", column_name]].copy()
    df_plot["month"] = df_plot["system:time_start"].apply(get_month_num)
    df_plot["year"] = df_plot["system:time_start"].apply(get_year)

    fig, ax = plt.subplots(figsize=(14, 7))

    years = sorted(df_plot["year"].unique())
    n_years = len(years)

    # Use coolwarm colormap: blue (early) to red (recent)
    colors = plt.cm.coolwarm(np.linspace(0, 1, n_years))

    for idx, year in enumerate(years):
        year_data = df_plot[df_plot["year"] == year].sort_values("month")
        ax.plot(
            year_data["month"],
            year_data[column_name],
            marker="o",
            markersize=5,
            linewidth=2,
            color=colors[idx],
            label=str(year),
            alpha=0.8,
        )

    month_names = [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ]

    ax.set_xlabel("Month", fontsize=12, fontweight="bold")
    ax.set_ylabel(
        "NDVI" if var_type == "ndvi" else "Rainfall (mm)",
        fontsize=12,
        fontweight="bold",
    )
    ax.set_title(
        f'Monthly {"NDVI" if var_type == "ndvi" else "Precipitation"} by Year - {column_name}\n(Blue=Early Years, Red=Recent Years)',
        fontsize=14,
        fontweight="bold",
        pad=15,
    )
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(month_names)
    ax.grid(True, alpha=0.3, linestyle="-", axis="y")
    ax.set_axisbelow(True)
    if ylim:
        ax.set_ylim(ylim)
    ax.legend(bbox_to_anchor=(1.05, 1), loc="upper left", ncol=2, fontsize=8)

    plt.tight_layout()

    safe_name = column_name.replace(" ", "_").replace("(", "").replace(")", "")
    filename = OUTPUT_DIR / "timeseries" / f"timeseries_{var_type}_{safe_name}.png"
    plt.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"    [OK] Saved time series: {filename}")


def create_heatmap(df, column_name, var_type="ndvi"):
    """Create a heatmap showing values across years and months."""
    df_plot = df[["system:time_start", column_name]].copy()
    df_plot["month"] = df_plot["system:time_start"].apply(get_month_num)
    df_plot["year"] = df_plot["system:time_start"].apply(get_year)

    # Pivot to create year x month matrix
    pivot_data = df_plot.pivot(index="year", columns="month", values=column_name)

    fig, ax = plt.subplots(figsize=(12, 8))

    # Create heatmap
    cmap = "YlGn" if var_type == "ndvi" else "Blues"
    sns.heatmap(
        pivot_data,
        annot=False,
        fmt=".2f",
        cmap=cmap,
        cbar_kws={"label": "NDVI" if var_type == "ndvi" else "Rainfall (mm)"},
        linewidths=0.5,
        ax=ax,
    )

    month_names = [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ]
    ax.set_xticklabels(month_names)
    ax.set_xlabel("Month", fontsize=12, fontweight="bold")
    ax.set_ylabel("Year", fontsize=12, fontweight="bold")
    ax.set_title(
        f'{"NDVI" if var_type == "ndvi" else "Precipitation"} Heatmap - {column_name}',
        fontsize=14,
        fontweight="bold",
        pad=15,
    )

    plt.tight_layout()

    safe_name = column_name.replace(" ", "_").replace("(", "").replace(")", "")
    filename = OUTPUT_DIR / "enhanced" / f"heatmap_{var_type}_{safe_name}.png"
    plt.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"    [OK] Saved heatmap: {filename}")


def create_anomaly_plot(df, column_name, var_type="ndvi", ylim=None):
    """Create anomaly plot showing deviations from monthly means."""
    df_plot = df[["system:time_start", column_name]].copy()
    df_plot["month"] = df_plot["system:time_start"].apply(get_month_num)
    df_plot["year"] = df_plot["system:time_start"].apply(get_year)

    # Calculate monthly climatology (mean for each month)
    monthly_mean = df_plot.groupby("month")[column_name].mean()

    # Calculate anomalies
    df_plot["anomaly"] = df_plot.apply(
        lambda row: row[column_name] - monthly_mean[row["month"]], axis=1
    )

    fig, ax = plt.subplots(figsize=(14, 7))

    # Plot anomalies as bars
    colors = ["red" if x < 0 else "blue" for x in df_plot["anomaly"]]
    ax.bar(
        df_plot["system:time_start"],
        df_plot["anomaly"],
        color=colors,
        alpha=0.6,
        width=20,
    )

    # Add zero line
    ax.axhline(y=0, color="black", linestyle="-", linewidth=1)

    ax.set_xlabel("Date", fontsize=12, fontweight="bold")
    ax.set_ylabel(
        f'{"NDVI" if var_type == "ndvi" else "Precipitation"} Anomaly',
        fontsize=12,
        fontweight="bold",
    )
    ax.set_title(
        f'{"NDVI" if var_type == "ndvi" else "Precipitation"} Anomalies from Monthly Mean - {column_name}',
        fontsize=14,
        fontweight="bold",
        pad=15,
    )
    ax.grid(True, alpha=0.3, linestyle="-", axis="y")
    ax.set_axisbelow(True)
    if ylim:
        ax.set_ylim(ylim)

    plt.tight_layout()

    safe_name = column_name.replace(" ", "_").replace("(", "").replace(")", "")
    filename = OUTPUT_DIR / "enhanced" / f"anomaly_{var_type}_{safe_name}.png"
    plt.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"    [OK] Saved anomaly plot: {filename}")


def create_timeseries_with_confidence(df, column_name, var_type="ndvi", ylim=None):
    """
    Create time series with mean line and confidence intervals (std error bands).
    Shows the average seasonal pattern with uncertainty.
    """
    df_plot = df[["system:time_start", column_name]].copy()
    df_plot["month"] = df_plot["system:time_start"].apply(get_month_num)
    df_plot["year"] = df_plot["system:time_start"].apply(get_year)

    # Calculate monthly statistics
    monthly_stats = (
        df_plot.groupby("month")[column_name]
        .agg(["mean", "std", "count"])
        .reset_index()
    )
    monthly_stats["se"] = monthly_stats["std"] / np.sqrt(monthly_stats["count"])
    monthly_stats["ci_lower"] = monthly_stats["mean"] - 1.96 * monthly_stats["se"]
    monthly_stats["ci_upper"] = monthly_stats["mean"] + 1.96 * monthly_stats["se"]

    fig, ax = plt.subplots(figsize=(14, 7))

    # Plot mean line
    ax.plot(
        monthly_stats["month"],
        monthly_stats["mean"],
        color="darkblue",
        linewidth=3,
        marker="o",
        markersize=8,
        label="Mean",
        zorder=3,
    )

    # Plot confidence interval
    ax.fill_between(
        monthly_stats["month"],
        monthly_stats["ci_lower"],
        monthly_stats["ci_upper"],
        alpha=0.3,
        color="lightblue",
        label="95% Confidence Interval",
    )

    # Plot individual years as thin lines in background
    years = sorted(df_plot["year"].unique())
    for year in years:
        year_data = df_plot[df_plot["year"] == year].sort_values("month")
        ax.plot(
            year_data["month"],
            year_data[column_name],
            color="gray",
            linewidth=0.5,
            alpha=0.3,
            zorder=1,
        )

    month_names = [
        "Jan",
        "Feb",
        "Mar",
        "Apr",
        "May",
        "Jun",
        "Jul",
        "Aug",
        "Sep",
        "Oct",
        "Nov",
        "Dec",
    ]

    ax.set_xlabel("Month", fontsize=12, fontweight="bold")
    ax.set_ylabel(
        "NDVI" if var_type == "ndvi" else "Rainfall (mm)",
        fontsize=12,
        fontweight="bold",
    )
    ax.set_title(
        f'Monthly {"NDVI" if var_type == "ndvi" else "Precipitation"} with 95% Confidence Interval - {column_name}',
        fontsize=14,
        fontweight="bold",
        pad=15,
    )
    ax.set_xticks(range(1, 13))
    ax.set_xticklabels(month_names)
    ax.grid(True, alpha=0.3, linestyle="-", axis="y")
    ax.set_axisbelow(True)
    if ylim:
        ax.set_ylim(ylim)
    ax.legend(loc="best", fontsize=10)

    plt.tight_layout()

    safe_name = column_name.replace(" ", "_").replace("(", "").replace(")", "")
    filename = (
        OUTPUT_DIR
        / "timeseries_confidence"
        / f"timeseries_ci_{var_type}_{safe_name}.png"
    )
    plt.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"    [OK] Saved confidence interval plot: {filename}")


def create_continuous_timeseries(df, column_name, var_type="ndvi", ylim=None):
    """
    Create continuous time series from 2000-2024 with rolling average.
    Shows long-term trends and variability.
    """
    df_plot = df[["system:time_start", column_name]].copy()
    df_plot = df_plot.sort_values("system:time_start")

    # Calculate rolling averages (12-month window)
    df_plot["rolling_12m"] = df_plot[column_name].rolling(window=12, center=True).mean()

    fig, ax = plt.subplots(figsize=(16, 7))

    # Plot original data
    ax.plot(
        df_plot["system:time_start"],
        df_plot[column_name],
        color="lightgray",
        linewidth=1,
        alpha=0.6,
        label="Monthly Values",
    )

    # Plot rolling average
    ax.plot(
        df_plot["system:time_start"],
        df_plot["rolling_12m"],
        color="darkred",
        linewidth=2.5,
        label="12-Month Rolling Average",
    )

    ax.set_xlabel("Year", fontsize=12, fontweight="bold")
    ax.set_ylabel(
        "NDVI" if var_type == "ndvi" else "Rainfall (mm)",
        fontsize=12,
        fontweight="bold",
    )
    ax.set_title(
        f"Continuous Time Series (2000-2024) - {column_name}",
        fontsize=14,
        fontweight="bold",
        pad=15,
    )
    ax.grid(True, alpha=0.3, linestyle="-", axis="y")
    ax.set_axisbelow(True)
    if ylim:
        ax.set_ylim(ylim)
    ax.legend(loc="best", fontsize=10)

    plt.tight_layout()

    safe_name = column_name.replace(" ", "_").replace("(", "").replace(")", "")
    filename = (
        OUTPUT_DIR / "continuous_timeseries" / f"continuous_{var_type}_{safe_name}.png"
    )
    plt.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"    [OK] Saved continuous time series: {filename}")


def create_scatter_regression(df_ndvi, df_precip, column_name, ndvi_limits=None):
    """
    Create scatter plots showing relationship between NDVI and precipitation.
    Shows both monthly and yearly aggregated relationships.
    """
    # Prepare data
    df_combined = pd.DataFrame()
    df_combined["date"] = df_ndvi["system:time_start"]
    df_combined["ndvi"] = df_ndvi[column_name]
    df_combined["precip"] = df_precip[column_name]
    df_combined["month"] = df_combined["date"].dt.month
    df_combined["year"] = df_combined["date"].dt.year

    # Remove any rows with missing data
    df_combined = df_combined.dropna()

    # Create figure with two subplots
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 7))

    # LEFT: Monthly data points
    scatter1 = ax1.scatter(
        df_combined["precip"],
        df_combined["ndvi"],
        c=df_combined["month"],
        cmap="twilight",
        alpha=0.6,
        s=50,
        edgecolors="black",
        linewidth=0.5,
    )

    # Add regression line for monthly data
    if len(df_combined) > 1:
        z1 = np.polyfit(df_combined["precip"], df_combined["ndvi"], 1)
        p1 = np.poly1d(z1)
        x_line = np.linspace(
            df_combined["precip"].min(), df_combined["precip"].max(), 100
        )
        ax1.plot(
            x_line, p1(x_line), "r--", linewidth=2, label=f"y={z1[0]:.4f}x+{z1[1]:.4f}"
        )

        # Calculate R²
        from scipy import stats

        _, _, r_value, p_value, _ = stats.linregress(
            df_combined["precip"], df_combined["ndvi"]
        )
        ax1.text(
            0.05,
            0.95,
            f"R² = {r_value**2:.3f}\np < {p_value:.4f}",
            transform=ax1.transAxes,
            fontsize=11,
            verticalalignment="top",
            bbox=dict(boxstyle="round", facecolor="white", alpha=0.8),
        )

    ax1.set_xlabel("Monthly Precipitation (mm)", fontsize=12, fontweight="bold")
    ax1.set_ylabel("NDVI", fontsize=12, fontweight="bold")
    ax1.set_title(
        "Monthly NDVI vs Precipitation", fontsize=13, fontweight="bold", pad=10
    )
    ax1.grid(True, alpha=0.3, linestyle="-", axis="both")
    ax1.set_axisbelow(True)
    if ndvi_limits:
        ax1.set_ylim(ndvi_limits)
    ax1.legend(loc="lower right")

    # Add colorbar for months
    cbar1 = plt.colorbar(scatter1, ax=ax1)
    cbar1.set_label("Month", fontsize=10, fontweight="bold")

    # RIGHT: Yearly means
    yearly_data = (
        df_combined.groupby("year")
        .agg({"ndvi": "mean", "precip": "mean"})
        .reset_index()
    )

    # Color by year (blue to red)
    colors = plt.cm.coolwarm(np.linspace(0, 1, len(yearly_data)))
    for idx, row in yearly_data.iterrows():
        ax2.scatter(
            row["precip"],
            row["ndvi"],
            color=colors[idx],
            s=100,
            edgecolors="black",
            linewidth=1,
            alpha=0.8,
            label=str(int(row["year"])),
        )

    # Add regression line for yearly data
    if len(yearly_data) > 1:
        z2 = np.polyfit(yearly_data["precip"], yearly_data["ndvi"], 1)
        p2 = np.poly1d(z2)
        x_line2 = np.linspace(
            yearly_data["precip"].min(), yearly_data["precip"].max(), 100
        )
        ax2.plot(
            x_line2,
            p2(x_line2),
            "k--",
            linewidth=2,
            label=f"y={z2[0]:.4f}x+{z2[1]:.4f}",
        )

        # Calculate R² for yearly
        _, _, r_value2, p_value2, _ = stats.linregress(
            yearly_data["precip"], yearly_data["ndvi"]
        )
        ax2.text(
            0.05,
            0.95,
            f"R² = {r_value2**2:.3f}\np < {p_value2:.4f}",
            transform=ax2.transAxes,
            fontsize=11,
            verticalalignment="top",
            bbox=dict(boxstyle="round", facecolor="white", alpha=0.8),
        )

    ax2.set_xlabel("Annual Mean Precipitation (mm)", fontsize=12, fontweight="bold")
    ax2.set_ylabel("Annual Mean NDVI", fontsize=12, fontweight="bold")
    ax2.set_title(
        "Annual Mean NDVI vs Precipitation\n(Blue=Early, Red=Recent)",
        fontsize=13,
        fontweight="bold",
        pad=10,
    )
    ax2.grid(True, alpha=0.3, linestyle="-", axis="both")
    ax2.set_axisbelow(True)
    if ndvi_limits:
        ax2.set_ylim(ndvi_limits)

    fig.suptitle(
        f"NDVI vs Precipitation Relationships - {column_name}",
        fontsize=15,
        fontweight="bold",
        y=0.98,
    )

    plt.tight_layout()

    safe_name = column_name.replace(" ", "_").replace("(", "").replace(")", "")
    filename = OUTPUT_DIR / "scatter_regression" / f"scatter_{safe_name}.png"
    plt.savefig(filename, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"    [OK] Saved scatter regression plot: {filename}")


def main():
    """Main execution function."""
    print("=" * 80)
    print("West Africa NDVI and Rainfall Visualization Suite")
    print("=" * 80)
    print()

    # Load data
    print("Loading NDVI data...")
    df_ndvi = load_and_combine_data("ndvi")
    print(
        f"[OK] NDVI data loaded: {len(df_ndvi)} records from {df_ndvi['system:time_start'].min()} to {df_ndvi['system:time_start'].max()}"
    )

    print("\nLoading precipitation data...")
    df_precip = load_and_combine_data("precipitation")
    print(
        f"[OK] Precipitation data loaded: {len(df_precip)} records from {df_precip['system:time_start'].min()} to {df_precip['system:time_start'].max()}"
    )

    # Get all site columns (exclude time column)
    sites = [col for col in df_ndvi.columns if col != "system:time_start"]
    print(f"\n[OK] Found {len(sites)} sites to process")

    # Calculate global y-axis limits for consistent scales across all sites
    print("\nCalculating global y-axis limits for consistent scales...")
    ndvi_min = df_ndvi[sites].min().min()
    ndvi_max = df_ndvi[sites].max().max()
    precip_min = df_precip[sites].min().min()
    precip_max = df_precip[sites].max().max()

    # Add 5% padding for better visualization
    ndvi_range = ndvi_max - ndvi_min
    precip_range = precip_max - precip_min
    ndvi_limits = (ndvi_min - 0.05 * ndvi_range, ndvi_max + 0.05 * ndvi_range)
    # For precipitation, ensure minimum is at least 0 (can't have negative rainfall)
    precip_limits = (
        max(0, precip_min - 0.05 * precip_range),
        precip_max + 0.05 * precip_range,
    )

    # Calculate anomaly limits (for centered plots around zero)
    # Calculate anomalies for all sites to find global max
    ndvi_anomalies = []
    precip_anomalies = []
    for site in sites:
        # NDVI anomalies
        df_temp = df_ndvi[["system:time_start", site]].copy()
        df_temp["month"] = df_temp["system:time_start"].dt.month
        monthly_mean_ndvi = df_temp.groupby("month")[site].mean()
        df_temp["anomaly"] = df_temp.apply(
            lambda row: row[site] - monthly_mean_ndvi[row["month"]], axis=1
        )
        ndvi_anomalies.extend(df_temp["anomaly"].tolist())

        # Precip anomalies
        df_temp = df_precip[["system:time_start", site]].copy()
        df_temp["month"] = df_temp["system:time_start"].dt.month
        monthly_mean_precip = df_temp.groupby("month")[site].mean()
        df_temp["anomaly"] = df_temp.apply(
            lambda row: row[site] - monthly_mean_precip[row["month"]], axis=1
        )
        precip_anomalies.extend(df_temp["anomaly"].tolist())

    max_ndvi_anomaly = max(abs(min(ndvi_anomalies)), abs(max(ndvi_anomalies))) * 1.05
    max_precip_anomaly = (
        max(abs(min(precip_anomalies)), abs(max(precip_anomalies))) * 1.05
    )
    ndvi_anomaly_limits = (-max_ndvi_anomaly, max_ndvi_anomaly)
    precip_anomaly_limits = (-max_precip_anomaly, max_precip_anomaly)

    print(f"  NDVI limits: {ndvi_limits[0]:.3f} to {ndvi_limits[1]:.3f}")
    print(
        f"  Precipitation limits: {precip_limits[0]:.1f} to {precip_limits[1]:.1f} mm"
    )
    print(
        f"  NDVI anomaly limits: {ndvi_anomaly_limits[0]:.3f} to {ndvi_anomaly_limits[1]:.3f}"
    )
    print(
        f"  Precipitation anomaly limits: {precip_anomaly_limits[0]:.1f} to {precip_anomaly_limits[1]:.1f} mm"
    )
    print()

    # Process each site
    print("=" * 80)
    print("Generating visualizations...")
    print("=" * 80)
    print()

    for i, site in enumerate(sites, 1):
        print(f"[{i}/{len(sites)}] Processing: {site}")
        print("-" * 80)

        # NDVI plots
        print("  NDVI visualizations:")
        create_combined_plot(df_ndvi, site, "ndvi", ylim=ndvi_limits)
        create_boxplot_only(df_ndvi, site, "ndvi", ylim=ndvi_limits)
        create_timeseries_colored(df_ndvi, site, "ndvi", ylim=ndvi_limits)
        create_timeseries_with_confidence(df_ndvi, site, "ndvi", ylim=ndvi_limits)
        create_continuous_timeseries(df_ndvi, site, "ndvi", ylim=ndvi_limits)
        create_heatmap(df_ndvi, site, "ndvi")
        create_anomaly_plot(df_ndvi, site, "ndvi", ylim=ndvi_anomaly_limits)

        # Precipitation plots
        print("  Precipitation visualizations:")
        create_combined_plot(df_precip, site, "precipitation", ylim=precip_limits)
        create_boxplot_only(df_precip, site, "precipitation", ylim=precip_limits)
        create_timeseries_colored(df_precip, site, "precipitation", ylim=precip_limits)
        create_timeseries_with_confidence(
            df_precip, site, "precipitation", ylim=precip_limits
        )
        create_continuous_timeseries(
            df_precip, site, "precipitation", ylim=precip_limits
        )
        create_heatmap(df_precip, site, "precipitation")
        create_anomaly_plot(
            df_precip, site, "precipitation", ylim=precip_anomaly_limits
        )

        # Scatter regression (NDVI vs Precipitation)
        print("  Scatter regression:")
        create_scatter_regression(df_ndvi, df_precip, site, ndvi_limits=ndvi_limits)

        print()

    print("=" * 80)
    print("[OK] All visualizations generated successfully!")
    print("=" * 80)
    print(f"\nOutput directory: {OUTPUT_DIR.absolute()}")
    print(f"  - Combined plots: {(OUTPUT_DIR / 'combined').absolute()}")
    print(f"  - Boxplots: {(OUTPUT_DIR / 'boxplots').absolute()}")
    print(f"  - Time series (colored): {(OUTPUT_DIR / 'timeseries').absolute()}")
    print(
        f"  - Time series (confidence): {(OUTPUT_DIR / 'timeseries_confidence').absolute()}"
    )
    print(
        f"  - Continuous time series: {(OUTPUT_DIR / 'continuous_timeseries').absolute()}"
    )
    print(f"  - Scatter regression: {(OUTPUT_DIR / 'scatter_regression').absolute()}")
    print(f"  - Enhanced visualizations: {(OUTPUT_DIR / 'enhanced').absolute()}")
    print()
    # Updated count: 18 sites × (7 NDVI + 7 precipitation + 1 scatter) = 18 × 15 = 270
    print(
        f"Total plots generated: {len(sites) * 15} ({len(sites)} sites × 15 plot types)"
    )
    print()


if __name__ == "__main__":
    main()
