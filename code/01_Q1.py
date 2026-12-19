"""Q1: raw World Bank file -> world map.   Run: python code/01_Q1.py
Output: figures/fig_q1.svg (numbers are printed to the console)"""
import importlib
S = importlib.import_module("00_setup")        # module name starts with a digit
(FIG, EE, SRC, BEST, plt, choropleth, seq_legend, hdr, show,
 raw, chk, df, v23, world, w, k, focus, fc) = (
    S.FIG, S.EE, S.SRC, S.BEST, S.plt, S.choropleth, S.seq_legend, S.hdr, S.show,
    S.raw, S.chk, S.df, S.v23, S.world, S.w, S.k, S.focus, S.fc)
R = {}

# ---- Q1.1 join check, aggregates removed, economies and 2023 values
R["q1_1_join_check"] = chk.drop_duplicates("Country Code")["_merge"].value_counts().to_dict()
R["q1_1_unmatched_codes"] = chk.loc[chk["_merge"] != "both", "Country Code"].unique().tolist()
R["q1_1_rows_in_raw_file"] = int(raw.shape[0])
R["q1_1_aggregates_removed"] = int(chk["Country Code"].nunique() - df["Country Code"].nunique())
R["q1_1_economies_remaining"] = int(df["Country Code"].nunique())
R["q1_1_economies_with_2023_value"] = int(len(v23))

# ---- Q1.2 three joins
R["map_units"] = int(len(world)); R["map_crs"] = str(world.crs)
R["q1_2_matches_by_key"] = {c: int(world[c].isin(v23.index).sum())
                            for c in ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]}
best = max(R["q1_2_matches_by_key"], key=R["q1_2_matches_by_key"].get)
R["q1_2_best_key"] = best
assert best == BEST, "setup uses a different key than the best one"

# ---- Q1.3 anti-joins on the best key (before recoding), then the recode
map_no_value = world[~world[best].isin(v23.index)][["ADMIN", "ISO_A3", "ISO_A3_EH", "ADM0_A3"]]
data_no_map = df[(df.year == 2023) & df.remit.notna() & ~df["Country Code"].isin(world[best])]
R["q1_3_anti_map_without_value"] = int(len(map_no_value))
R["q1_3_anti_data_without_map"] = int(len(data_no_map))
R["q1_3_iso_a3_missing_minus99"] = world.loc[world.ISO_A3 == "-99", "ADMIN"].tolist()
R["q1_3_recoded_unit"] = "Kosovo: KOS -> XKX"       # done in 00_setup.py (world['key'])
R["q1_3_final_map_units_with_value"] = int(world["rem23"].notna().sum())
R["q1_3_still_missing_reasons"] = {
    "no 2023 value in WB file (map unit exists, data NaN)": world.loc[
        world.key.isin(df["Country Code"]) & world.rem23.isna(), "ADMIN"].tolist(),
    "not in WB file at all (territories/disputed/Antarctica)": world.loc[
        ~world.key.isin(df["Country Code"]), "ADMIN"].tolist()}

# ---- Q1.4 focus country
R["q1_4_k"] = k; R["q1_4_focus"] = {"iso3": fc, "country": focus["country"]}
R["q1_4_value_2023"] = float(v23[fc]) if fc in v23.index else "no value"
R["q1_4_has_map_unit"] = bool((world.key == fc).any())

# ---- Q1.5 map, Equal Earth, no Antarctica
fig, ax = plt.subplots(figsize=(11, 5.6))
choropleth(ax, w.to_crs(EE), "rem23"); seq_legend(ax)
ax.set_title("Personal remittances received (% of GDP), 2023\n"
             f"Projection: Equal Earth (EPSG:8857). {SRC}", fontsize=10)
fig.savefig(FIG / "fig_q1.svg", bbox_inches="tight"); plt.close(fig)

# ---- console report
hdr("Q1.1  Raw file -> clean country-year table")
show("Rows (codes) in raw file", R["q1_1_rows_in_raw_file"])
show("Metadata join: matched / unmatched codes",
     f"{R['q1_1_join_check'].get('both', 0)} / {R['q1_1_join_check'].get('left_only', 0)}"
     f"  (unmatched: {', '.join(R['q1_1_unmatched_codes']) or 'none'})")
show("Aggregates removed (no Region)", R["q1_1_aggregates_removed"])
show("ECONOMIES REMAINING", R["q1_1_economies_remaining"])
show("ECONOMIES WITH A 2023 VALUE", R["q1_1_economies_with_2023_value"])

hdr(f"Q1.2  Map units (of {R['map_units']}, CRS {R['map_crs']}) receiving a value, by join key")
for c, n in R["q1_2_matches_by_key"].items():
    show(c, f"{n}{'   <- best' if c == best else ''}")

hdr(f"Q1.3  Anti-joins on {best}, recode, final count")
show("Map units with no data value", R["q1_3_anti_map_without_value"])
show("2023 data economies with no map unit", R["q1_3_anti_data_without_map"])
show("ISO_A3 == '-99' (never joins)", ", ".join(R["q1_3_iso_a3_missing_minus99"]))
show("Recoded unit", R["q1_3_recoded_unit"])
show("FINAL MAP UNITS WITH A VALUE", f"{R['q1_3_final_map_units_with_value']} of {R['map_units']}")
for why, lst in R["q1_3_still_missing_reasons"].items():
    show(f"Still empty - {why}", len(lst))
    print("      " + ", ".join(lst))

hdr("Q1.4  Focus country")
show("Registration last 3 digits N -> k", f"{S.N} -> {k}")
show("Focus country", f"{focus['country']} ({fc})")
v = R["q1_4_value_2023"]
show("2023 value (% of GDP)", f"{v:.2f}" if not isinstance(v, str) else v)
show("Has a map unit after the join", "yes" if R["q1_4_has_map_unit"] else "no")

hdr("Q1.5  Map")
show("Saved", "figures/fig_q1.svg  (Equal Earth, no Antarctica, YlGnBu, gray = no data)")
