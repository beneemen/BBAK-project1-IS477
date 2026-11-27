"""STEP 4: answer the four research questions. Saves tables to outputs/tables, figures to outputs/figures,
and a text summary to outputs/analysis_summary.txt."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy import stats
from config import *

LINES = []
def say(*a):
    s = " ".join(str(x) for x in a); print(s); LINES.append(s)

def demean(d, cols, by):
    d = d.copy()
    for c in cols: d[c] = d[c] - d.groupby(by)[c].transform("mean")
    return d

def corr(x, y): return stats.pearsonr(x, y)
def corr_by_year(d, x, y): return pd.Series({yr: corr(g[x], g[y])[0] for yr, g in d.groupby("year")})


def main():
    ensure_dirs(); plt.rcParams.update({"figure.dpi": 120, "axes.spines.top": False, "axes.spines.right": False})
    df = pd.read_csv(INTEGRATED_CSV, dtype={"state_fips": str})
    inc = df.dropna(subset=["median_household_income"])

    overview = df.groupby("year").agg(avg_home_value=("home_value", "mean"), avg_income=("median_household_income", "mean"),
        avg_unemployment=("unemployment_rate", "mean"), mortgage_rate=("mortgage_rate", "first"), avg_value_to_income=("value_to_income", "mean"))
    overview.round(2).to_csv(TABLES / "national_overview_by_year.csv"); say("OVERVIEW (simple mean across states)\n", overview.round(2))

    # RQ1
    home = df.pivot(index="state_name", columns="year", values="home_value"); real = df.pivot(index="state_name", columns="year", values="home_value_real")
    rq1 = pd.DataFrame({"value_2015": home[START_YEAR], "value_2024": home[END_YEAR]})
    rq1["change_$"] = rq1.value_2024 - rq1.value_2015; rq1["change_pct"] = (rq1.value_2024 / rq1.value_2015 - 1) * 100
    rq1["real_change_pct"] = (real[END_YEAR] / real[START_YEAR] - 1) * 100
    rq1.round(1).to_csv(TABLES / "rq1_home_value_change_by_state.csv")
    say(f"\nRQ1: median change {rq1.change_pct.median():.0f}% nominal, {rq1.real_change_pct.median():.0f}% real; real declines: {list(rq1[rq1.real_change_pct < 0].index)}")
    say("Fastest growth:", ", ".join(f"{s} ({v:.0f}%)" for s, v in rq1.change_pct.nlargest(5).items()))
    say("Slowest growth:", ", ".join(f"{s} ({v:.0f}%)" for s, v in rq1.change_pct.nsmallest(5).items()))

    # RQ2
    r, p = corr(inc.median_household_income, inc.home_value); r_real, _ = corr(inc.income_real, inc.home_value_real)
    slope, icpt = np.polyfit(inc.median_household_income, inc.home_value, 1)
    w = demean(inc, ["home_value", "median_household_income"], "state_name"); r_within, _ = corr(w.median_household_income, w.home_value)
    by_inc = corr_by_year(inc, "median_household_income", "home_value")
    say(f"\nRQ2: n={len(inc)} pooled r={r:.3f} (p={p:.1e}); real-$ r={r_real:.3f}; within-state r={r_within:.3f}; slope=${slope:.2f} per $1")
    say("Correlation by year:", by_inc.round(3).to_dict())

    # RQ3
    r3, p3 = corr(df.unemployment_rate, df.home_value)
    wa = demean(df, ["home_value", "unemployment_rate"], "state_name"); wx = demean(df[df.year != 2020], ["home_value", "unemployment_rate"], "state_name")
    tw = demean(wa, ["home_value", "unemployment_rate"], "year"); by_un = corr_by_year(df, "unemployment_rate", "home_value")
    rq3 = pd.Series({"pooled": r3, "within_state_all_years": corr(wa.unemployment_rate, wa.home_value)[0],
                     "within_state_excl_2020": corr(wx.unemployment_rate, wx.home_value)[0], "state_and_year_demeaned": corr(tw.unemployment_rate, tw.home_value)[0]})
    pd.concat([rq3.rename("pearson_r"), by_un.rename("pearson_r").rename(lambda y: f"year_{y}")]).round(3).to_csv(TABLES / "rq3_unemployment_correlations.csv")
    say(f"\nRQ3: pooled r={r3:.3f} (p={p3:.3f}); other approaches:", rq3.round(3).to_dict()); say("Correlation by year:", by_un.round(3).to_dict())

    # RQ4
    ratio = df.pivot(index="state_name", columns="year", values="value_to_income")
    rq4 = pd.DataFrame({"ratio_2015": ratio[START_YEAR], "ratio_2024": ratio[END_YEAR]}); rq4["change"] = rq4.ratio_2024 - rq4.ratio_2015
    rq4["change_pct"] = (rq4.ratio_2024 / rq4.ratio_2015 - 1) * 100; rq4.round(3).to_csv(TABLES / "rq4_ratio_change_by_state.csv")
    say(f"\nRQ4: average ratio {rq4.ratio_2015.mean():.2f} -> {rq4.ratio_2024.mean():.2f}; rose in {(rq4.change > 0).sum()} of {len(rq4)} states")
    say("Largest increases:", ", ".join(f"{s} ({v:.2f})" for s, v in rq4.change.nlargest(8).items()))
    say("Smallest changes:", ", ".join(f"{s} ({v:.2f})" for s, v in rq4.change.nsmallest(5).items()))

    # Mortgage (supplementary)
    r_m, _ = corr(overview.mortgage_rate, overview.avg_home_value); say(f"\nMortgage rate vs mean home value (n=10): r={r_m:.2f}")

    # ---- figures ----
    fig, ax = plt.subplots(figsize=(9, 5))
    for st in home.index: ax.plot(home.columns, home.loc[st] / 1e3, color="lightgray", lw=.8)
    for st, c in [("Idaho", "tab:red"), ("Florida", "tab:orange"), ("California", "tab:green"), ("West Virginia", "tab:blue")]: ax.plot(home.columns, home.loc[st] / 1e3, color=c, lw=2, label=st)
    ax.plot(home.columns, home.mean() / 1e3, "k--", lw=2, label="50-state mean"); ax.legend()
    ax.set(title="RQ1: Annual average home value by state", xlabel="Year", ylabel="Home value ($ thousands)"); fig.tight_layout(); fig.savefig(FIGURES / "rq1_home_values_by_state.png"); plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5)); sc = ax[0].scatter(inc.median_household_income / 1e3, inc.home_value / 1e3, c=inc.year, cmap="viridis", s=16)
    xs = np.linspace(inc.median_household_income.min(), inc.median_household_income.max(), 50); ax[0].plot(xs / 1e3, (slope * xs + icpt) / 1e3, "r--"); plt.colorbar(sc, ax=ax[0], label="Year")
    ax[0].set(title=f"RQ2: Income vs. home value (r = {r:.2f})", xlabel="Median household income ($ thousands)", ylabel="Home value ($ thousands)")
    ax[1].bar(by_inc.index, by_inc.values); ax[1].set(ylim=(0, 1), title="Correlation within each year", xlabel="Year", ylabel="Pearson r"); fig.tight_layout(); fig.savefig(FIGURES / "rq2_income_vs_home_value.png"); plt.close(fig)

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.5)); sc = ax[0].scatter(df.unemployment_rate, df.home_value / 1e3, c=df.year, cmap="viridis", s=14); plt.colorbar(sc, ax=ax[0], label="Year")
    ax[0].set(title=f"RQ3: Unemployment vs. home value (r = {r3:.2f})", xlabel="Unemployment rate (%)", ylabel="Home value ($ thousands)")
    ax[1].bar(by_un.index, by_un.values, color=["tab:red" if v > 0 else "tab:blue" for v in by_un]); ax[1].axhline(0, color="k", lw=.8)
    ax[1].set(title="Correlation within each year", xlabel="Year", ylabel="Pearson r"); fig.tight_layout(); fig.savefig(FIGURES / "rq3_unemployment_vs_home_value.png"); plt.close(fig)

    o = rq4.sort_values("change"); sel = pd.concat([o.head(5), o.tail(10)]); fig, ax = plt.subplots(figsize=(8, 6))
    ax.barh(sel.index, sel.change, color=["tab:blue"] * 5 + ["tab:red"] * 10); ax.axvline(0, color="k", lw=.8)
    ax.set(title="RQ4: Change in home value-to-income ratio, 2015 to 2024", xlabel="Change in ratio (years of income)"); fig.tight_layout(); fig.savefig(FIGURES / "rq4_value_to_income_change.png"); plt.close(fig)

    fig, ax = plt.subplots(figsize=(7.5, 4)); ax.plot(overview.index, overview.mortgage_rate, "o-", color="tab:red"); ax.set_ylabel("30-year mortgage rate (%)", color="tab:red")
    a2 = ax.twinx(); a2.spines["right"].set_visible(True); a2.plot(overview.index, overview.avg_home_value / 1e3, "s-", color="tab:blue"); a2.set_ylabel("Mean state home value ($ thousands)", color="tab:blue")
    ax.set_title("Mortgage rate vs. average home value"); fig.tight_layout(); fig.savefig(FIGURES / "mortgage_vs_home_value.png"); plt.close(fig)

    (ROOT / "outputs" / "analysis_summary.txt").write_text("\n".join(LINES) + "\n")


if __name__ == "__main__":
    main()
