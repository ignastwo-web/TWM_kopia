import pandas as pd


def main():
    gravity = pd.read_parquet("data/cepii_gravity_1948-2021.parquet")
    imports = pd.read_parquet("data/wits_imports_2015.parquet")
    initiations = pd.read_parquet("data/wto_initiations_1995-2014.parquet")
    measures = pd.read_parquet("data/wto_measures_1995-2014.parquet")
    initiations_by_reporter = pd.read_parquet(
        "data/wto_initiations_by_reporter.parquet"
    )
    measures_by_reporter = pd.read_parquet("data/wto_measures_by_reporter.parquet")

    for df in [
        gravity,
        imports,
        initiations,
        measures,
        initiations_by_reporter,
        measures_by_reporter,
    ]:
        print(df.describe(include="all").T.to_string())


if __name__ == "__main__":
    main()
