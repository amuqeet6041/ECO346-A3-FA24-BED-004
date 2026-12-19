"""Bonus: Dorling cartogram (circle area = population 2023, colour = remittances 2023).
Run: python code/04_bonus.py     Output: figures/fig_bonus.svg
(cartogram_dorling() is R-only, so the same idea is coded by hand: circles repel until no overlap.)"""
import importlib
S = importlib.import_module("00_setup")
(FIG, EE, NOD, io, np, pd, plt, cmap, norm, URL_WDI, read_bytes, seq_legend, hdr, show, w) = (
    S.FIG, S.EE, S.NOD, S.io, S.np, S.pd, S.plt, S.cmap, S.norm, S.URL_WDI, S.read_bytes,
    S.seq_legend, S.hdr, S.show, S.w)
R = {}

wdi = pd.read_csv(io.BytesIO(read_bytes(URL_WDI)), usecols=["iso3", "year", "pop"])
pop = wdi[wdi.year == 2023].set_index("iso3")["pop"]
b = w.copy()
b["pop23"] = b["key"].map(pop)
b = b[b.pop23.notna()].to_crs(EE)
b["geometry"] = b.geometry.centroid
xy = np.c_[b.geometry.x, b.geometry.y]; xy0 = xy.copy()
rad = np.sqrt(b.pop23.values); rad = rad / rad.max() * 1_050_000      # radius ~ sqrt(pop) => area ~ pop
for _ in range(400):                                                   # repel overlaps
    d = xy[:, None, :] - xy[None, :, :]; dist = np.hypot(d[..., 0], d[..., 1]) + 1e-9
    ov = (rad[:, None] + rad[None, :]) * 1.02 - dist; np.fill_diagonal(ov, 0)
    xy += (np.where(ov > 0, ov / dist / 2, 0)[..., None] * d).sum(1) * 0.5
    xy += (xy0 - xy) * 0.01                                            # stay near true position
b["px"], b["py"] = xy[:, 0], xy[:, 1]; b["rad"] = rad

fig, ax = plt.subplots(figsize=(12, 6.2))
for _, r in b.iterrows():
    ax.add_patch(plt.Circle((r.px, r.py), r.rad, fc=NOD if np.isnan(r.rem23) else cmap(norm(r.rem23)),
                            ec="white", lw=.4))
for _, r in b.sort_values("pop23", ascending=False).head(12).iterrows():
    ax.text(r.px, r.py, r.ADMIN.replace("United States of America", "USA").replace("Russia", "RUS")[:12],
            ha="center", va="center", fontsize=6)
ax.set_xlim(b.px.min() - 1.2e6, b.px.max() + 1.2e6); ax.set_ylim(b.py.min() - 1.2e6, b.py.max() + 1.2e6)
ax.set_aspect("equal"); ax.set_axis_off(); seq_legend(ax)
ax.set_title("Dorling cartogram: remittances received (% of GDP), 2023; circle area = population 2023\n"
             "Projection of positions: Equal Earth (EPSG:8857). Source: World Bank WDI; Natural Earth 1:110m",
             fontsize=9)
fig.savefig(FIG / "fig_bonus.svg", bbox_inches="tight"); plt.close(fig)

pw = b.dropna(subset=["rem23"])
top = pw.sort_values("pop23", ascending=False).head(6)
R["bonus_top_pop_with_value"] = top[["ADMIN", "pop23", "rem23"]].round(2).to_dict("records")
R["bonus_units_drawn"] = int(len(b))

# ---- console report
hdr("Bonus  Dorling cartogram of 2023 remittances (circle area = population)")
show("Circles drawn (map units with a 2023 population)", R["bonus_units_drawn"])
show("  of which gray (no remittance value)", int(b.rem23.isna().sum()))
print("\n  Six most populous countries with a remittance value:")
print(f"  {'Country':<28}{'Population (m)':>16}{'% of GDP':>12}")
for _, r in top.iterrows():
    print(f"  {r.ADMIN:<28}{r.pop23 / 1e6:>16.1f}{r.rem23:>12.2f}")
show("Saved", "figures/fig_bonus.svg")
