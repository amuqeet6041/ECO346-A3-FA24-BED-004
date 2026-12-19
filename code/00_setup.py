"""ECO346 A3 (FA24-BED-004) - shared setup. Imported by 01_Q1.py ... 04_bonus.py.
Reads every file straight from the course repository (no local copies), cleans the
World Bank file, joins it to the map and defines the shared palette/helpers.
Running it alone just checks that the setup works:  python code/00_setup.py
"""
import io, re, urllib.request, warnings
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch

REG = "FA24-BED-004"
BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
RAW = BASE + "external/wb_remittances_raw/"
URL_MAP = BASE + "geo/world_ne110.gpkg"
URL_REM = RAW + "API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
URL_META = RAW + "Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
URL_CTRY = BASE + "countries.csv"
URL_WDI = BASE + "wdi_multi.csv"

ROOT = Path(__file__).resolve().parent.parent
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
warnings.filterwarnings("ignore", message=".*non conformant file extension")
plt.rcParams.update({"svg.fonttype": "none", "font.size": 9})
EE, MERC = "EPSG:8857", "EPSG:3857"
SRC = "Source: World Bank WDI (BX.TRF.PWKR.DT.GD.ZS); Natural Earth 1:110m"


def read_bytes(url):                       # straight from the link, kept in memory
    with urllib.request.urlopen(url, timeout=120) as r:
        return r.read()


def hdr(t):                                # section banner for the console report
    print(f"\n{'=' * 78}\n{t}\n{'=' * 78}")


def show(label, value):                    # aligned "label : value" line
    print(f"  {label:<68}{value}")


# ---- World Bank file: skip 4 note lines, one row per country-year, drop aggregates
raw = pd.read_csv(io.BytesIO(read_bytes(URL_REM)), skiprows=4)
raw = raw.loc[:, ~raw.columns.str.startswith("Unnamed")]
meta = pd.read_csv(io.BytesIO(read_bytes(URL_META)))
years = [c for c in raw.columns if re.fullmatch(r"\d{4}", c)]
long = raw.melt(id_vars=["Country Name", "Country Code"], value_vars=years,
                var_name="year", value_name="remit")
long["year"] = long["year"].astype(int)
chk = long.merge(meta[["Country Code", "Region", "IncomeGroup"]], on="Country Code",
                 how="left", indicator=True)
assert (chk["_merge"] == "both").mean() > 0.99, "metadata join failed"
df = chk[chk["Region"].notna()].drop(columns="_merge")            # aggregates have no Region
v23 = df[df.year == 2023].dropna(subset=["remit"]).set_index("Country Code")["remit"]
v13 = df[df.year == 2013].dropna(subset=["remit"]).set_index("Country Code")["remit"]
names = df.drop_duplicates("Country Code").set_index("Country Code")["Country Name"]

# ---- Map joined on the best key (ISO_A3_EH, chosen in 01_Q1.py); Kosovo recoded KOS -> XKX
world = gpd.read_file(io.BytesIO(read_bytes(URL_MAP)))
BEST = "ISO_A3_EH"
world["key"] = world[BEST].where(world[BEST] != "-99", world["ADM0_A3"]).replace({"KOS": "XKX"})
world["rem23"] = world["key"].map(v23)

# ---- Focus country from the registration number
ctry = pd.read_csv(io.BytesIO(read_bytes(URL_CTRY)))
N = int(REG[-3:]); k = ((N - 1) % 217) + 1
focus = ctry.iloc[k - 1]; fc = focus["iso3"]

# ---- Palette + helpers shared by all maps
w = world[world.CONTINENT != "Antarctica"].copy()
bins = [0, 1, 2, 5, 10, 15, 25, 50]
lab = ["0 - 1", "1 - 2", "2 - 5", "5 - 10", "10 - 15", "15 - 25", "25 +"]
cmap = ListedColormap(plt.get_cmap("YlGnBu")(np.linspace(0.12, 0.95, len(lab))))
norm = BoundaryNorm(bins[:-1] + [1e9], cmap.N)
NOD = "#c8c8c8"                            # gray = no data


def choropleth(ax, gdf, col, cmap=cmap, norm=norm):
    gdf[gdf[col].isna()].plot(ax=ax, color=NOD, edgecolor="white", linewidth=.3)
    gdf[gdf[col].notna()].plot(ax=ax, column=col, cmap=cmap, norm=norm,
                               edgecolor="white", linewidth=.3)
    ax.set_axis_off()


def seq_legend(ax, loc="lower left", title="% of GDP"):
    h = [Patch(fc=cmap(i), ec="none", label=l) for i, l in enumerate(lab)]
    h.append(Patch(fc=NOD, ec="none", label="No data"))
    ax.legend(handles=h, title=title, loc=loc, frameon=False, fontsize=8, title_fontsize=8)


if __name__ == "__main__":
    print(f"OK: {len(df['Country Code'].unique())} economies, {len(world)} map units, "
          f"focus k={k} -> {focus['country']} ({fc})")
