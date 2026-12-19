"""Q2: projections change what a map says.   Run: python code/02_Q2.py
Output: figures/fig_q2.svg (numbers are printed to the console)"""
import importlib
S = importlib.import_module("00_setup")
(FIG, EE, MERC, SRC, NOD, plt, pd, Patch, cmap, lab, choropleth, hdr, w) = (
    S.FIG, S.EE, S.MERC, S.SRC, S.NOD, S.plt, S.pd, S.Patch, S.cmap, S.lab, S.choropleth,
    S.hdr, S.w)
R = {}

# ---- Q2.1 continent share of total area (no Antarctica) in both projections
def shares(crs):
    a = w.to_crs(crs).area
    return a.groupby(w.CONTINENT).sum() / a.sum() * 100

t = pd.DataFrame({"Web Mercator (EPSG:3857) %": shares(MERC),
                  "Equal Earth (EPSG:8857) %": shares(EE)}).round(1)
t["Difference (pp)"] = (t.iloc[:, 0] - t.iloc[:, 1]).round(1)
t = t.sort_values("Equal Earth (EPSG:8857) %", ascending=False)
t.index.name = "Continent"
R["q2_1_table"] = t.reset_index().to_dict("records")
assert abs(shares(MERC).sum() - 100) < 1e-6          # shares add to 100

# ---- Q2.2 Mercator beside Equal Earth
fig, axs = plt.subplots(1, 2, figsize=(18, 5.2))
for ax, crs, nm in zip(axs, [MERC, EE], ["Web Mercator (EPSG:3857)", "Equal Earth (EPSG:8857)"]):
    choropleth(ax, w.to_crs(crs), "rem23")
    ax.set_title(f"Remittances received (% of GDP), 2023\nProjection: {nm}", fontsize=10)
fig.legend(handles=[Patch(fc=cmap(i), label=l) for i, l in enumerate(lab)] + [Patch(fc=NOD, label="No data")],
           title="% of GDP", loc="lower center", ncol=8, frameon=False, fontsize=8, title_fontsize=8,
           bbox_to_anchor=(.5, .04))
fig.text(.5, .0, SRC, ha="center", fontsize=8)
fig.savefig(FIG / "fig_q2.svg", bbox_inches="tight"); plt.close(fig)

# ---- console report
hdr("Q2.1  Continent share of total area, Antarctica excluded (%)")
print(t.to_string(float_format=lambda x: f"{x:.1f}"))
af, eu = t.loc["Africa"], t.loc["Europe"]
print(f"\n  Africa : {af.iloc[0]:.1f}% (Mercator) vs {af.iloc[1]:.1f}% (Equal Earth)")
print(f"  Europe : {eu.iloc[0]:.1f}% (Mercator) vs {eu.iloc[1]:.1f}% (Equal Earth)")
hdr("Q2.2  Map")
S.show("Saved", "figures/fig_q2.svg  (Web Mercator beside Equal Earth)")
