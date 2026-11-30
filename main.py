import pandas as pd


def main():
    gravity = pd.read_parquet("data/cepii_gravity_1948-2021.parquet")
    imports = pd.read_parquet("data/wits_imports_2015.parquet")
    initiations = pd.read_parquet("data/wto_initiations.parquet")
    measures = pd.read_parquet("data/wto_measures.parquet")

    for df in [gravity, imports, initiations, measures]:
        print(df.describe(include="all").T.to_string())


if __name__ == "__main__":
    main()
