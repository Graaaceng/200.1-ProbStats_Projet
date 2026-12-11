import marimo

__generated_with = "0.25.1"
app = marimo.App(width="medium")


@app.cell
def _():
    import marimo as mo
    import pandas as pd
    import matplotlib.pyplot as plt
    import seaborn as sns
    from scipy import stats

    return mo, pd, plt, sns


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Projet probabilités et statistiques IT - Météo
    """)
    return


@app.cell
def _():
    precipitation_sum_month_key = "rre150m0"
    temperature_2m_avg_month_key = "tre200m0"
    timestamp_key = "reference_timestamp"
    station_abbr_key = "station_abbr"
    return (
        precipitation_sum_month_key,
        temperature_2m_avg_month_key,
        timestamp_key,
    )


@app.cell
def _(pd, timestamp_key):
    station_data = pd.read_csv("data/evo.csv", delimiter=";")
    station_data[timestamp_key] = pd.to_datetime(
        station_data[timestamp_key], dayfirst=True
    )
    station_data["month"] = pd.DatetimeIndex(station_data[timestamp_key]).month
    station_data["year"] = pd.DatetimeIndex(station_data[timestamp_key]).year

    station_data = station_data[station_data["year"] < station_data["year"].max()]

    station_data
    return (station_data,)


@app.cell
def _(precipitation_sum_month_key, station_data):
    summer_months = [6, 7, 8]
    summer = (
        station_data[station_data["month"].isin(summer_months)]
        .groupby("year")[precipitation_sum_month_key]
        .sum()
        .rename("total_summer_prec")
    )

    summer
    return (summer,)


@app.cell
def _(precipitation_sum_month_key, station_data):
    winter_months = [12, 1, 2]

    winter_rows = station_data[station_data["month"].isin(winter_months)].copy()
    winter_rows["winter_year"] = winter_rows.apply(
        lambda r: r["year"] if r["month"] == 12 else r["year"] - 1,
        axis=1,
    )

    winter = (
        winter_rows.groupby("winter_year")[precipitation_sum_month_key]
        .sum()
        .rename("total_winter_prec")
    )

    winter
    return (winter,)


@app.cell
def _(station_data, temperature_2m_avg_month_key):
    avg_temperature = (
        station_data.groupby("year")[temperature_2m_avg_month_key]
        .mean()
        .rename("avg_temperature")
    )

    avg_temperature
    return (avg_temperature,)


@app.cell
def _(pd, summer, winter):
    prec_data = (
        pd.concat([summer, winter], axis=1)
        .reset_index()
        .rename(columns={"index": "year"})
    )

    prec_data
    return (prec_data,)


@app.cell
def _(avg_temperature, pd):
    temperature_data = (
        pd.concat([avg_temperature], axis=1)
        .reset_index()
        .rename(columns={"index": "year"})
    )

    temperature_data
    return (temperature_data,)


@app.cell
def _(pd, prec_data, temperature_data):
    n_years = 6
    first_year = temperature_data["year"].min()

    def group_years(df):
        df["period"] = first_year + ((df["year"] - first_year) // n_years) * n_years
        g = df.drop(columns="year").groupby("period")
        grouped = pd.concat(
            [g.mean(), g.std().add_suffix("_std")], axis=1
        ).reset_index()
        grouped["x"] = grouped["period"] + (n_years - 1) / 2

        return grouped

    prec_grouped = group_years(prec_data)
    temp_grouped = group_years(temperature_data)

    temp_error = 0.5 * temp_grouped["avg_temperature_std"]
    temp_grouped["lower"] = temp_grouped["avg_temperature"] - temp_error
    temp_grouped["upper"] = temp_grouped["avg_temperature"] + temp_error
    temp_grouped
    return n_years, prec_grouped, temp_grouped


@app.cell
def _(n_years, plt, prec_grouped, sns, station_data, temp_grouped):
    fig, ax1 = plt.subplots(figsize=(12, 6))

    width = n_years * 0.4
    ax1.bar(
        prec_grouped["x"] - width / 2,
        prec_grouped["total_summer_prec"],
        width=width,
        color="#113DDB",
        label="Été (juin-août)",
    )
    ax1.bar(
        prec_grouped["x"] + width / 2,
        prec_grouped["total_winter_prec"],
        width=width,
        color="#6983E5",
        label="Hiver (décembre-février)",
    )
    ax1.set_xlabel(f"Années groupées par {n_years} ans")
    ax1.set_ylabel("Précipitations saisonnières moyennes [mm]", color="#113DDB")
    ax1.tick_params(axis="y", labelcolor="#113DDB")

    ax2 = ax1.twinx()
    sns.lineplot(
        data=temp_grouped,
        x="x",
        y="avg_temperature",
        ax=ax2,
        marker="o",
        color="orange",
        label="Température moyenne [°C]",
    )
    ax2.fill_between(
        temp_grouped["x"],
        temp_grouped["lower"],
        temp_grouped["upper"],
        color="orange",
        alpha=0.2,
    )

    ax2.set_ylabel("Température moyenne [°C]", color="orange")
    ax2.tick_params(axis="y", labelcolor="orange")

    h1, l1 = ax1.get_legend_handles_labels()
    h2, l2 = ax2.get_legend_handles_labels()
    ax1.legend(h1 + h2, l1 + l2, loc="upper left")
    ax2.legend([])

    plt.title(
        f"Précipitations estivales vs hivernales et température moyenne à {station_data['station_abbr'].iloc[0]}"
    )
    plt.tight_layout()
    plt.show()
    return


@app.cell
def _(mo, prec_data):
    prec_data["total_prec"] = (
        prec_data["total_summer_prec"] + prec_data["total_winter_prec"]
    )

    _mean = prec_data["total_prec"].mean()
    _std = prec_data["total_prec"].std()

    mo.md(
        f"Moyenne des précipitations estivales + hivernales de {prec_data['year'].min()} à {prec_data['year'].max()} : **{_mean:.3f} ± {_std:.3f} mm**"
    )
    return


if __name__ == "__main__":
    app.run()
