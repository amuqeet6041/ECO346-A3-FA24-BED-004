"""Q3: mapping change 2013 -> 2023.   Run: python code/03_Q3.py
Output: figures/fig_q3.svg (numbers are printed to the console)"""
import importlib, math
S = importlib.import_module("00_setup")
(FIG, EE, SRC, NOD, np, plt, Patch, ListedColormap, BoundaryNorm, choropleth,
 hdr, show, v23, v13, names, world, fc) = (
    S.FIG, S.EE, S.SRC, S.NOD, S.np, S.plt, S.Patch, S.ListedColormap, S.BoundaryNorm,
    S.choropleth, S.hdr, S.show, S.v23, S.v13, S.names, S.world, S.fc)
R = {}

# ---- Q3.1 change = 2023 minus 2013, percentage points of GDP
chg = (v23 - v13).dropna().rename("change_pp")
world["chg"] = world["key"].map(chg)
onmap = world[world.chg.notna() & (world.CONTINENT != "Antarctica")]
R["q3_1_economies_with_change_all_wb"] = int(len(chg))
R["q3_1_on_map_with_change"] = int(len(onmap))
R["q3_1_on_map_falls"] = int((onmap.chg < 0).sum())
R["q3_1_on_map_rises"] = int((onmap.chg > 0).sum())
R["q3_1_falls_all_wb"] = int((chg < 0).sum())
imax, imin = onmap.chg.idxmax(), onmap.chg.idxmin()
for nm, i in [("rise", imax), ("fall", imin)]:
    c = onmap.loc[i, "key"]
    R[f"q3_1_largest_{nm}_on_map"] = [onmap.loc[i, "ADMIN"], round(float(onmap.loc[i, "chg"]), 2),
                                      float(v13[c]), float(v23[c])]
R["q3_1_largest_rise_all_wb"] = [names[chg.idxmax()], round(float(chg.max()), 2)]
R["q3_1_largest_fall_all_wb"] = [names[chg.idxmin()], round(float(chg.min()), 2)]
R["q3_1_focus_change"] = round(float(chg[fc]), 2) if fc in chg.index else "no change can be computed"
R["q3_1_focus_2013_2023"] = [float(v13.get(fc, np.nan)), float(v23.get(fc, np.nan))]

# ---- Q3.2 diverging map, midpoint 0, equal length both sides
lim = math.ceil(onmap.chg.abs().max() / 5) * 5
R["q3_2_symmetric_limit_pp"] = lim
edges = np.array([-lim, -10, -5, -2, -0.5, 0.5, 2, 5, 10, lim])
assert np.allclose(edges, -edges[::-1])              # symmetric around 0
div = ListedColormap(plt.get_cmap("RdBu")(np.linspace(0.05, 0.95, len(edges) - 1)))   # red = fall
dnorm = BoundaryNorm(edges, div.N)
dl = ["< -10", "-10 to -5", "-5 to -2", "-2 to -0.5", "-0.5 to +0.5 (about zero)",
      "+0.5 to +2", "+2 to +5", "+5 to +10", "> +10"]
fig, ax = plt.subplots(figsize=(11, 5.6))
wc = world[world.CONTINENT != "Antarctica"].to_crs(EE)
choropleth(ax, wc, "chg", div, dnorm)
ax.legend(handles=[Patch(fc=div(i), label=l) for i, l in enumerate(dl)] + [Patch(fc=NOD, label="No data")],
          title="Change, pp of GDP\n(red = fall, blue = rise)", loc="lower left", frameon=False,
          fontsize=8, title_fontsize=8)
ax.set_title("Change in personal remittances received, 2013 to 2023 (percentage points of GDP)\n"
             f"Diverging scale centred on 0, equal length both sides (+/-{lim} pp). "
             f"Projection: Equal Earth (EPSG:8857). {SRC}", fontsize=9)
fig.savefig(FIG / "fig_q3.svg", bbox_inches="tight"); plt.close(fig)

# ---- console report
hdr("Q3.1  Change in remittances, 2023 minus 2013 (percentage points of GDP)")
show("Countries on the map with a change", R["q3_1_on_map_with_change"])
show("  of which show a fall", R["q3_1_on_map_falls"])
show("  of which show a rise", R["q3_1_on_map_rises"])
show("(all World Bank economies with a change / falls)",
     f"{R['q3_1_economies_with_change_all_wb']} / {R['q3_1_falls_all_wb']}")
n, d, a, b = R["q3_1_largest_rise_on_map"]
show("Largest rise (on map)", f"{n}: {d:+.2f} pp  ({a:.2f} -> {b:.2f})")
n, d, a, b = R["q3_1_largest_fall_on_map"]
show("Largest fall (on map)", f"{n}: {d:+.2f} pp  ({a:.2f} -> {b:.2f})")
show("Largest rise / fall incl. economies with no map unit",
     f"{R['q3_1_largest_rise_all_wb'][0]} {R['q3_1_largest_rise_all_wb'][1]:+.2f} / "
     f"{R['q3_1_largest_fall_all_wb'][0]} {R['q3_1_largest_fall_all_wb'][1]:+.2f}")
fcg = R["q3_1_focus_change"]
show(f"Focus country ({fc})",
     fcg if isinstance(fcg, str) else f"{fcg:+.2f} pp  ({R['q3_1_focus_2013_2023'][0]:.2f} -> "
                                      f"{R['q3_1_focus_2013_2023'][1]:.2f})")
hdr("Q3.2  Map")
show("Saved", f"figures/fig_q3.svg  (RdBu, midpoint 0, symmetric +/-{lim} pp)")
