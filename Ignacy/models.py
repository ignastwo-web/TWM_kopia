"""Gravity models of bilateral imports (2015) with anti-dumping (AD) variables.

Follows the idea of Vandenbussche & Zanardi (2006): besides the direct effect of
AD actions on the targeted exporter, heavy AD use by an importer may "chill"
imports from all of its partners (reputation effect).

Data
----
* data/wits_imports_2015.parquet       - total imports, reporter = importer (d), partner = exporter (o)
* data/cepii_gravity_1948-2021.parquet - gravity covariates, year 2015
* data/wto_initiations_1995-2014.parquet, data/wto_measures_1995-2014.parquet
  - WTO matrices "Reporting Member vs Exporter", cumulative counts 1995 - mid-2014
    (rows: exporter targeted, columns: country initiating / imposing AD)

Run (from the repo root):  uv run --with statsmodels python Ignacy/models.py
"""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

YEAR = 2015
HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"  # repo-level data folder

EU28 = [
    "AUT", "BEL", "BGR", "CYP", "CZE", "DEU", "DNK", "ESP", "EST", "FIN", "FRA",
    "GBR", "GRC", "HRV", "HUN", "IRL", "ITA", "LTU", "LUX", "LVA", "MLT", "NLD",
    "POL", "PRT", "ROU", "SVK", "SVN", "SWE",
]
# Customs unions whose AD actions are notified by one member but apply to all.
UNION_MEMBERS = {
    "EU": EU28,
    "ZAF": ["ZAF", "BWA", "LSO", "NAM", "SWZ"],  # SACU
    "RUS": ["RUS", "BLR", "KAZ"],  # Customs Union of the EurAsEC, 2011-2014
}

# WITS codes that differ from the ISO3 codes used by CEPII.
WITS_FIX = {"ROM": "ROU", "SER": "SRB", "SUD": "SDN", "ZAR": "COD", "MNT": "MNE", "TMP": "TLS"}

# WTO country names -> ISO3 ("EU" is a pseudo-code expanded later).
WTO_NAMES = {
    "Algeria": "DZA", "Argentina": "ARG", "Armenia": "ARM", "Australia": "AUS",
    "Austria": "AUT", "Bahrain": "BHR", "Bangladesh": "BGD", "Belarus": "BLR",
    "Belgium": "BEL", "Bosnia and Herzegovina": "BIH", "Brazil": "BRA",
    "Bulgaria": "BGR", "Canada": "CAN", "Chile": "CHL", "China": "CHN",
    "Colombia": "COL", "Costa Rica": "CRI", "Croatia": "HRV", "Cuba": "CUB",
    "Czech Republic": "CZE", "Denmark": "DNK", "Dominican Republic": "DOM",
    "Ecuador": "ECU", "Egypt": "EGY", "El Salvador": "SLV", "Estonia": "EST",
    "European Union": "EU", "Faeroe Islands": "FRO", "Finland": "FIN",
    "Former Yugoslav Republic of Macedonia": "MKD", "France": "FRA",
    "Georgia": "GEO", "Germany": "DEU", "Greece": "GRC", "Guatemala": "GTM",
    "Honduras": "HND", "Hong Kong, China": "HKG", "Hungary": "HUN",
    "India": "IND", "Indonesia": "IDN", "Iran, Islamic Republic of": "IRN",
    "Ireland": "IRL", "Israel": "ISR", "Italy": "ITA", "Jamaica": "JAM",
    "Japan": "JPN", "Jordan": "JOR", "Kazakhstan": "KAZ", "Kenya": "KEN",
    "Korea, Democratic People's Republic of": "PRK", "Korea, Republic of": "KOR",
    "Kuwait": "KWT", "Latvia": "LVA", "Libyan Arab Jamahiriya": "LBY",
    "Liechtenstein": "LIE", "Lithuania": "LTU", "Luxembourg": "LUX",
    "Macao, China": "MAC", "Malawi": "MWI", "Malaysia": "MYS", "Mexico": "MEX",
    "Moldova": "MDA", "Morocco": "MAR", "Mozambique": "MOZ", "Nepal": "NPL",
    "Netherlands": "NLD", "New Zealand": "NZL", "Nicaragua": "NIC",
    "Nigeria": "NGA", "Norway": "NOR", "Oman": "OMN", "Pakistan": "PAK",
    "Panama": "PAN", "Paraguay": "PRY", "Peru": "PER", "Philippines": "PHL",
    "Poland": "POL", "Portugal": "PRT", "Qatar": "QAT", "Romania": "ROU",
    "Russian Federation": "RUS", "Saudi Arabia": "SAU", "Serbia": "SRB",
    "Serbia and Montenegro": "SRB", "Singapore": "SGP", "Slovak Republic": "SVK",
    "Slovenia": "SVN", "South Africa": "ZAF", "Spain": "ESP", "Sri Lanka": "LKA",
    "Sweden": "SWE", "Switzerland": "CHE", "Taipei, Chinese": "TWN",
    "Thailand": "THA", "Trinidad and Tobago": "TTO", "Turkey": "TUR",
    "Ukraine": "UKR", "United Arab Emirates": "ARE", "United Kingdom": "GBR",
    "United States": "USA", "Uruguay": "URY", "Uzbekistan": "UZB",
    "Venezuela, Bolivarian Republic of": "VEN", "Viet Nam": "VNM",
    "Yugoslavia, Socialist Federal Republic of": None, "Zimbabwe": "ZWE",
}


# --------------------------------------------------------------------------- data
def load_trade() -> pd.DataFrame:
    w = pd.read_parquet(DATA / "wits_imports_2015.parquet")
    w = w.rename(columns={"ReporterISO3": "iso_d", "PartnerISO3": "iso_o",
                          "TradeValue in 1000 USD": "imports"})
    w = w[(w.iso_d != "All") & (w.iso_d != "EUN")]
    w["iso_d"] = w.iso_d.replace(WITS_FIX)
    w["iso_o"] = w.iso_o.replace(WITS_FIX)
    w = w[w.iso_o != w.iso_d]
    w = w.groupby(["iso_o", "iso_d"], as_index=False)["imports"].sum()
    w["imports"] = w.imports / 1000  # million USD
    return w


def load_gravity() -> pd.DataFrame:
    cols = ["iso3_o", "iso3_d", "gdp_o", "gdp_d", "pop_o", "pop_d", "dist", "contig",
            "comlang_off", "comcol", "col_dep_ever", "fta_wto", "wto_o", "wto_d",
            "eu_o", "eu_d"]
    g = pd.read_parquet(DATA / "cepii_gravity_1948-2021.parquet",
                        filters=[("year", "==", YEAR)], columns=cols + ["country_exists_o", "country_exists_d"])
    g = g[(g.country_exists_o == 1) & (g.country_exists_d == 1) & (g.iso3_o != g.iso3_d)]
    g = g.rename(columns={"iso3_o": "iso_o", "iso3_d": "iso_d"}).drop_duplicates(["iso_o", "iso_d"])
    return g[["iso_o", "iso_d"] + cols[2:]]


def load_ad_matrix(path: str, name: str) -> tuple[pd.DataFrame, pd.Series]:
    """Return (bilateral counts: iso_d x iso_o, importer totals against the world)."""
    raw = pd.read_parquet(path)
    header = raw.iloc[1].tolist()
    body = raw.iloc[2:].copy()
    body.columns = header
    body = body[body["Exporter"].isin(WTO_NAMES) | (body["Exporter"] == "Total")]
    body = body.set_index("Exporter").apply(pd.to_numeric, errors="coerce").fillna(0)

    totals = body.loc["Total"].drop("Total")  # per AD user, against all exporters
    body = body.drop(index="Total").drop(columns="Total")

    long = body.stack().rename(name).reset_index()
    long.columns = ["exp_name", "imp_name", name]
    long = long[long[name] > 0]
    long["iso_o"] = long.exp_name.map(WTO_NAMES)
    long["iso_d"] = long.imp_name.map(WTO_NAMES)
    long = long.dropna(subset=["iso_o", "iso_d"])

    # Expand customs-union notifications to their members (both sides for the EU).
    def expand(df, col):
        rows = []
        for code, members in UNION_MEMBERS.items():
            part = df[df[col] == code]
            for m in members:
                rows.append(part.assign(**{col: m}))
        return pd.concat([df[~df[col].isin(UNION_MEMBERS)]] + rows)

    long = expand(long, "iso_d")
    long.loc[long.iso_o == "EU", "iso_o"] = None  # EU-wide targets: give to each member
    eu_targets = long[long.iso_o.isna()]
    long = pd.concat([long.dropna(subset=["iso_o"])] +
                     [eu_targets.assign(iso_o=m) for m in EU28])
    long = long[long.iso_o != long.iso_d]
    bil = long.groupby(["iso_o", "iso_d"], as_index=False)[name].sum()

    tot = totals.rename(index=WTO_NAMES).rename(f"{name}_total_d").reset_index()
    tot.columns = ["iso_d", f"{name}_total_d"]
    tot = expand(tot, "iso_d").groupby("iso_d")[f"{name}_total_d"].sum()
    return bil, tot


def build() -> pd.DataFrame:
    trade = load_trade()
    grav = load_gravity()
    reporters = trade.iso_d.unique()
    # Rectangular reporter x partner set: an unreported flow of a reporter is a zero.
    df = grav[grav.iso_d.isin(reporters) & grav.iso_o.isin(trade.iso_o.unique())]
    df = df.merge(trade, on=["iso_o", "iso_d"], how="left")
    df["imports"] = df.imports.fillna(0)

    for path, name in [(DATA / "wto_initiations_1995-2014.parquet", "init"),
                       (DATA / "wto_measures_1995-2014.parquet", "meas")]:
        bil, tot = load_ad_matrix(path, name)
        df = df.merge(bil, on=["iso_o", "iso_d"], how="left")
        df[name] = df[name].fillna(0)
        df[f"{name}_total_d"] = df.iso_d.map(tot).fillna(0)
        # AD against everyone *else*: the chilling / reputation channel
        df[f"ln_{name}_others_d"] = np.log1p(df[f"{name}_total_d"] - df[name])
        df[f"ln_{name}_od"] = np.log1p(df[name])
        df[f"{name}_od_any"] = (df[name] > 0).astype(int)

    df["ad_user_d"] = (df.init_total_d > 0).astype(int)
    df = df.dropna(subset=["gdp_o", "gdp_d", "dist", "contig", "comlang_off",
                           "comcol", "fta_wto", "wto_o", "wto_d"])
    df["ln_gdp_o"] = np.log(df.gdp_o)
    df["ln_gdp_d"] = np.log(df.gdp_d)
    df["ln_dist"] = np.log(df.dist)
    df["ln_imports"] = np.log(df.imports.where(df.imports > 0))
    return df


# ------------------------------------------------------------------------- models
GRAV = "ln_gdp_o + ln_gdp_d + ln_dist + contig + comlang_off + comcol + fta_wto + wto_o + wto_d"
BIL = "ln_init_od"


def models(df: pd.DataFrame) -> dict:
    pos = df[df.imports > 0].copy()
    cl_pos = {"groups": pd.factorize(pos.iso_d)[0]}
    specs = {}

    specs["(1) OLS baseline"] = smf.ols(f"ln_imports ~ {GRAV}", pos).fit(
        cov_type="cluster", cov_kwds=cl_pos)
    specs["(2) OLS + AD user"] = smf.ols(f"ln_imports ~ {GRAV} + ad_user_d", pos).fit(
        cov_type="cluster", cov_kwds=cl_pos)
    specs["(3) OLS + AD intensity (initiations)"] = smf.ols(
        f"ln_imports ~ {GRAV} + ad_user_d + ln_init_others_d + ln_init_od", pos).fit(
        cov_type="cluster", cov_kwds=cl_pos)
    specs["(4) OLS + AD intensity (measures)"] = smf.ols(
        f"ln_imports ~ {GRAV} + ad_user_d + ln_meas_others_d + ln_meas_od", pos).fit(
        cov_type="cluster", cov_kwds=cl_pos)
    specs["(5) OLS, exporter + importer FE"] = smf.ols(
        "ln_imports ~ ln_dist + contig + comlang_off + comcol + fta_wto + ln_init_od"
        " + C(iso_o) + C(iso_d)", pos).fit(cov_type="cluster", cov_kwds=cl_pos)

    cl_all = {"groups": pd.factorize(df.iso_d)[0]}
    specs["(6) PPML + AD intensity, exporter FE"] = smf.glm(
        "imports ~ ln_gdp_d + ln_dist + contig + comlang_off + comcol + fta_wto + wto_d"
        " + ad_user_d + ln_init_others_d + ln_init_od + C(iso_o)",
        df, family=sm.families.Poisson()).fit(cov_type="cluster", cov_kwds=cl_all, maxiter=200)
    specs["(7) PPML, exporter + importer FE"] = smf.glm(
        "imports ~ ln_dist + contig + comlang_off + comcol + fta_wto + ln_init_od"
        " + C(iso_o) + C(iso_d)",
        df, family=sm.families.Poisson()).fit(cov_type="cluster", cov_kwds=cl_all, maxiter=200)
    return specs


def r2(r) -> float:
    """OLS R2; for PPML the squared correlation of fitted and actual imports."""
    if hasattr(r, "rsquared"):
        return float(r.rsquared)
    return float(np.corrcoef(r.model.endog, r.fittedvalues)[0, 1] ** 2)


def table(specs: dict) -> pd.DataFrame:
    rows = {}
    for name, r in specs.items():
        keep = [p for p in r.params.index if not p.startswith("C(")]
        col = {}
        for p in keep:
            stars = "***" if r.pvalues[p] < .01 else "**" if r.pvalues[p] < .05 else "*" if r.pvalues[p] < .1 else ""
            col[p] = f"{r.params[p]:.3f}{stars} ({r.bse[p]:.3f})"
        col["N"] = f"{int(r.nobs)}"
        col["R2"] = f"{r2(r):.3f}"
        rows[name] = col
    return pd.DataFrame(rows)


def main():
    df = build()
    pos = df[df.imports > 0]
    print(f"pairs: {len(df)}, positive flows: {len(pos)}, importers: {df.iso_d.nunique()}, "
          f"exporters: {df.iso_o.nunique()}, AD-user importers: {df[df.ad_user_d == 1].iso_d.nunique()}, "
          f"pairs with AD initiations: {(df.init > 0).sum()}")
    specs = models(df)
    t = table(specs)
    pd.set_option("display.width", 250)
    print(t.fillna("").to_string())

    out = {
        "sample": {"pairs": len(df), "positive": len(pos), "importers": int(df.iso_d.nunique()),
                   "exporters": int(df.iso_o.nunique()),
                   "ad_users": int(df[df.ad_user_d == 1].iso_d.nunique()),
                   "ad_pairs": int((df.init > 0).sum()), "meas_pairs": int((df.meas > 0).sum())},
        "models": {n: {"coef": {k: float(v) for k, v in r.params.items() if not k.startswith("C(")},
                       "se": {k: float(v) for k, v in r.bse.items() if not k.startswith("C(")},
                       "p": {k: float(v) for k, v in r.pvalues.items() if not k.startswith("C(")},
                       "n": int(r.nobs),
                       "r2": r2(r)}
                   for n, r in specs.items()},
        "top_ad_users": df.groupby("iso_d").init_total_d.first().sort_values(ascending=False)
                          .head(12).to_dict(),
        "top_targets": df.groupby("iso_o").init.sum().sort_values(ascending=False).head(10).to_dict(),
    }
    with open(HERE / "results.json", "w") as f:
        json.dump(out, f, indent=1, default=float)


if __name__ == "__main__":
    main()
