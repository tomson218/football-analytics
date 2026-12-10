"""
visualisation_data.py — Data visualisations from MySQL data warehouse (football_dw).
Data comes from fact_matches table and dim_* dimensions in Star Schema model.

This file serves as the entry point — imports functions from charts/ submodules
and runs all charts in one loop.
"""
from .data_loaders import load_matches_with_log
from .charts import (
    pie_chart,
    bar_chart,
    bar_chart_cards_global,
    time_series_plot,
    goals_histogram,
    box_plot,
    violin_plot,
    scatter_plot,
)


def visualizations_all():
    """Loads data from DB and generates all charts."""
    matches = load_matches_with_log()
    pie_chart(matches)
    bar_chart(matches)
    bar_chart_cards_global(matches)
    time_series_plot()
    goals_histogram(matches, 'FTHome', 'home')
    goals_histogram(matches, 'FTAway', 'away')
    box_plot(matches)
    violin_plot(matches)
    scatter_plot(matches)
    print("\nAll charts generated!")


if __name__ == '__main__':
    visualizations_all()
