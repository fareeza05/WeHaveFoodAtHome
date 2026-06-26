from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "etl" / "data" / "raw" / "2025-food-environment-atlas-data.xlsx"
OUTPUT = ROOT / "data" / "processed" / "county_food_metrics.csv"


def read_sheet(sheet_name: str, columns: list[str]) -> pd.DataFrame:
    return pd.read_excel(
        SOURCE,
        sheet_name=sheet_name,
        header=1,
        dtype={"FIPS": str},
        usecols=columns,
    )


def main() -> None:
    insecurity = read_sheet(
        "INSECURITY",
        ["FIPS", "State", "County", "FOODINSEC_21_23"],
    )
    access = read_sheet(
        "ACCESS",
        ["FIPS", "PCT_LACCESS_POP19"],
    )
    assistance = read_sheet(
        "ASSISTANCE",
        ["FIPS", "PCT_SNAP22"],
    )
    socioeconomic = read_sheet(
        "SOCIOECONOMIC",
        ["FIPS", "CHILDPOVRATE21", "MEDHHINC21"],
    )

    metrics = (
        insecurity.merge(access, on="FIPS", how="left")
        .merge(assistance, on="FIPS", how="left")
        .merge(socioeconomic, on="FIPS", how="left")
        .rename(
            columns={
                "FIPS": "fips",
                "State": "state",
                "County": "county",
                "FOODINSEC_21_23": "food_insecurity_rate",
                "PCT_LACCESS_POP19": "low_access_pct",
                "PCT_SNAP22": "snap_pct",
                "CHILDPOVRATE21": "child_poverty_rate",
                "MEDHHINC21": "median_income",
            }
        )
    )

    metrics = metrics[
        [
            "fips",
            "state",
            "county",
            "food_insecurity_rate",
            "low_access_pct",
            "snap_pct",
            "child_poverty_rate",
            "median_income",
        ]
    ]

    metric_columns = [
        "food_insecurity_rate",
        "low_access_pct",
        "snap_pct",
        "child_poverty_rate",
        "median_income",
    ]
    metrics[metric_columns] = metrics[metric_columns].replace([-9999, -8888], pd.NA)

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    metrics.to_csv(OUTPUT, index=False)

    print(f"Wrote {len(metrics):,} county rows to {OUTPUT}")
    print(metrics.head(10).to_string(index=False))


if __name__ == "__main__":
    main()
