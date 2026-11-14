"""UK grocery inflation by category: forecasts, pass-through and a scenario builder.

Run locally:  streamlit run app/streamlit_app.py
"""
import sys
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from ukgrocery.config import CATEGORIES  # noqa: E402
from ukgrocery.scenarios import GROUPS, PRESETS, scenario_delta  # noqa: E402

RES = ROOT / "results"
PROC = ROOT / "data" / "processed"
st.set_page_config(page_title="UK Grocery Inflation", page_icon="🛒", layout="wide")

LABELS = {k: v[1] for k, v in CATEGORIES.items()} | {"food": "Food (all)", "food_bev": "Food & non-alcoholic beverages"}
MODEL_NAMES = {"rw": "No change", "ar": "Own-history regression", "sarima": "SARIMA", "adl": "ADL (cost drivers)",
               "ensemble": "Ensemble (SARIMA + ADL)"}


@st.cache_data
def load():
    fc = pd.read_csv(RES / "forecast.csv", parse_dates=["month", "origin"])
    hist = pd.read_csv(RES / "history.csv", parse_dates=["month"])
    lp = pd.read_csv(RES / "lp_passthrough.csv")
    irf = pd.read_csv(RES / "var_irf.csv")
    summ = pd.read_csv(RES / "backtest_summary.csv")
    w = pd.read_csv(PROC / "cpi_weights.csv", index_col=0)
    cov = pd.read_csv(RES / "interval_coverage.csv")
    return fc, hist, lp, irf, summ, w, cov


fc, hist, lp, irf, summ, weights, cov = load()
origin = fc.origin.iloc[0]
w_now = weights.loc[weights.index.max()]

st.title("🛒 UK Grocery Inflation by Category")
st.caption(f"Forecasts of annual CPI inflation for 11 food and soft-drink categories, from {origin:%B %Y}. "
           "Built on ONS consumer price indices, World Bank commodity prices (converted to sterling), Bank of England "
           "exchange rates and ONS earnings. Forecasts are an ensemble of SARIMA and a commodity-driven ADL model, "
           "chosen in a 66-origin backtest (2010–2026).")

tab1, tab2, tab3, tab4, tab5 = st.tabs(["📈 Forecast", "🧺 All categories", "🔁 Pass-through", "🧪 Scenario builder", "📊 Backtest"])

with tab1:
    key = st.selectbox("Category", ["food", "food_bev"] + list(CATEGORIES), format_func=lambda k: LABELS[k])
    f = fc[fc.series == key]
    h = hist[(hist.series == key) & (hist.month >= "2018-01-01")]
    c1, c2, c3, c4 = st.columns(4)
    now = h.actual.iloc[-1]
    c1.metric(f"Annual inflation, {origin:%b %Y}", f"{now:.1f}%")
    c2.metric(f"Forecast, {f.month.iloc[5]:%b %Y}", f"{f.forecast.iloc[5]:.1f}%", f"{f.forecast.iloc[5] - now:+.1f} pp")
    c3.metric(f"Forecast, {f.month.iloc[-1]:%b %Y}", f"{f.forecast.iloc[-1]:.1f}%", f"{f.forecast.iloc[-1] - now:+.1f} pp")
    c4.metric("80% range in 12 months", f"{f.lo80.iloc[-1]:.1f}% to {f.hi80.iloc[-1]:.1f}%")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=h.month, y=h.actual, name="Actual", line=dict(color="#1B365D", width=2)))
    for lo, hi, name, col in [("lo95", "hi95", "95% interval", "rgba(46,109,180,0.12)"), ("lo80", "hi80", "80% interval", "rgba(46,109,180,0.28)")]:
        fig.add_trace(go.Scatter(x=pd.concat([f.month, f.month[::-1]]), y=pd.concat([f[hi], f[lo][::-1]]), fill="toself",
                                 fillcolor=col, line=dict(width=0), name=name))
    fig.add_trace(go.Scatter(x=f.month, y=f.forecast, name="Ensemble forecast", line=dict(color="#C0392B", width=2.5, dash="dash")))
    show_models = st.multiselect("Also show", ["adl", "sarima", "ar", "rw"], default=["adl", "sarima"], format_func=MODEL_NAMES.get)
    colours = {"adl": "#E07B24", "sarima": "#2E6DB4", "ar": "#8FB8E6", "rw": "#7F8C8D"}
    for m in show_models:
        fig.add_trace(go.Scatter(x=f.month, y=f[m], name=MODEL_NAMES[m], line=dict(color=colours[m], width=1.2, dash="dot")))
    fig.add_hline(y=0, line_width=0.6)
    fig.update_layout(height=460, yaxis_title="annual inflation (%)", hovermode="x unified",
                      legend=dict(orientation="h", y=-0.15), margin=dict(l=10, r=10, t=20, b=10))
    st.plotly_chart(fig, width="stretch")
    if key in CATEGORIES:
        st.caption(f"Commodity drivers for this category (in £): {', '.join(CATEGORIES[key][2])}; plus energy, "
                   "the exchange rate and wages.")
    tbl = f.set_index(f.month.dt.strftime("%b %Y"))[["forecast", "lo80", "hi80", "lo95", "hi95", "adl", "sarima", "rw"]]
    st.dataframe(tbl.rename(columns={"forecast": "Ensemble", "adl": "ADL", "sarima": "SARIMA", "rw": "No change"}).round(1),
                 width="stretch")

with tab2:
    st.subheader(f"Annual inflation now and in 12 months ({fc.month.max():%b %Y})")
    rows = []
    for k in CATEGORIES:
        g = fc[fc.series == k]
        rows.append({"Category": LABELS[k], "Weight (‰ of CPI)": w_now[k],
                     "Now": hist[(hist.series == k)].actual.iloc[-1], "In 6 months": g.forecast.iloc[5],
                     "In 12 months": g.forecast.iloc[-1], "80% low": g.lo80.iloc[-1], "80% high": g.hi80.iloc[-1]})
    t = pd.DataFrame(rows).sort_values("In 12 months", ascending=False)
    fig = go.Figure()
    fig.add_trace(go.Bar(y=t.Category, x=t["Now"], orientation="h", name=f"{origin:%b %Y}", marker_color="#8FB8E6"))
    fig.add_trace(go.Bar(y=t.Category, x=t["In 12 months"], orientation="h", name="in 12 months", marker_color="#C0392B",
                         error_x=dict(type="data", symmetric=False, array=t["80% high"] - t["In 12 months"],
                                      arrayminus=t["In 12 months"] - t["80% low"], color="#555")))
    fig.update_layout(barmode="group", height=520, xaxis_title="annual inflation (%)", margin=dict(l=10, r=10, t=10, b=10),
                      yaxis=dict(autorange="reversed"), legend=dict(orientation="h", y=-0.12))
    st.plotly_chart(fig, width="stretch")
    st.dataframe(t.set_index("Category").round(1), width="stretch")

with tab3:
    st.subheader("How much of a cost shock reaches the shelf, and how fast?")
    st.caption("Local projections: cumulative % change in each category's CPI after a 1% shock, estimated separately for "
               "every horizon with Newey-West standard errors. Commodities are in US$, so the exchange rate is a separate channel.")
    c1, c2, c3 = st.columns(3)
    cats = c1.multiselect("Categories", list(CATEGORIES) + ["food"], default=["oils_fats", "bread_cereals", "meat", "food"],
                          format_func=LABELS.get)
    shock = c2.radio("Shock", ["cost", "energy", "depreciation"], format_func={"cost": "category's commodity costs",
                     "energy": "energy (gas + oil)", "depreciation": "sterling depreciation"}.get)
    sample = c3.radio("Sample", ["2002-2026", "2002-2019"])
    fig = go.Figure()
    palette = ["#C0392B", "#2E6DB4", "#E07B24", "#1B365D", "#2E8B57", "#7F8C8D", "#8E44AD", "#16A085"]
    for k, colr in zip(cats, palette * 3):
        g = lp[(lp.series == k) & (lp.shock == shock) & (lp["sample"] == sample)]
        fig.add_trace(go.Scatter(x=g.h, y=g.beta, name=LABELS[k], line=dict(color=colr, width=2),
                                 error_y=dict(type="data", array=1.64 * g.se, visible=len(cats) == 1)))
    fig.add_hline(y=0, line_width=0.6)
    fig.update_layout(height=420, xaxis_title="months after the shock", yaxis_title="cumulative pass-through (elasticity)",
                      margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(fig, width="stretch")
    st.markdown("**VAR: response of total UK food CPI to a 10% shock** (90% Monte Carlo band)")
    lab = {"energy_usd": "Energy +10%", "food_commodities_usd": "Food commodities +10%", "fertiliser_usd": "Fertiliser +10%",
           "gbp_depreciation": "Sterling −10%"}
    fig2 = go.Figure()
    for s, colr in zip(lab, ["#C0392B", "#E07B24", "#2E8B57", "#2E6DB4"]):
        g = irf[irf.shock == s]
        fig2.add_trace(go.Scatter(x=g.h, y=g.response, name=lab[s], line=dict(color=colr, width=2)))
    fig2.add_hline(y=0, line_width=0.6)
    fig2.update_layout(height=340, xaxis_title="months", yaxis_title="UK food CPI, cumulative %",
                       margin=dict(l=10, r=10, t=10, b=10), legend=dict(orientation="h", y=-0.25))
    st.plotly_chart(fig2, width="stretch")

with tab4:
    st.subheader("What if…? Build a scenario")
    st.caption("Shocks are one-off, permanent moves in world prices (in US$) or sterling, applied in the first forecast "
               "month. Effects come from the local-projection pass-through estimates (full sample).")
    preset = st.selectbox("Start from a preset", ["(none)"] + list(PRESETS))
    base_shocks = PRESETS.get(preset, {})
    cols = st.columns(3)
    shocks = {}
    sliders = [("energy", "Energy (gas + oil) %")] + [(g, g.replace("_", " ").capitalize() + " %") for g in GROUPS] + [
        ("sterling", "Sterling vs US$ %")]
    for i, (k, lab_) in enumerate(sliders):
        shocks[k] = cols[i % 3].slider(lab_, -50, 50, int(base_shocks.get(k, 0)), step=1, key=f"{preset}-{k}")
    lp_full = lp[lp["sample"] == "2002-2026"]
    deltas = {k: scenario_delta(lp_full, k, shocks) for k in CATEGORIES}
    food_cls = [k for k, v in CATEGORIES.items() if v[0].startswith("01.1.")]
    wf = w_now[food_cls] / w_now[food_cls].sum()
    deltas["food"] = sum(wf[k] * deltas[k] for k in food_cls)
    base = fc[fc.series == "food"].sort_values("h")
    m1, m2 = st.columns(2)
    m1.metric(f"Food inflation, {base.month.iloc[-1]:%b %Y}: baseline", f"{base.forecast.iloc[-1]:.1f}%")
    m2.metric("With your scenario", f"{base.forecast.iloc[-1] + deltas['food'][-1]:.1f}%", f"{deltas['food'][-1]:+.2f} pp")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=base.month, y=base.forecast, name="baseline", line=dict(color="#1B365D", width=2)))
    fig.add_trace(go.Scatter(x=base.month, y=base.forecast + deltas["food"], name="scenario",
                             line=dict(color="#C0392B", width=2.5, dash="dash")))
    fig.update_layout(height=320, yaxis_title="annual food inflation (%)", margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig, width="stretch")
    d12 = pd.DataFrame({"Category": [LABELS[k] for k in CATEGORIES], "Effect after 12 months (pp)": [deltas[k][-1] for k in CATEGORIES],
                        "Effect after 6 months (pp)": [deltas[k][5] for k in CATEGORIES]}).sort_values("Effect after 12 months (pp)")
    fig3 = go.Figure(go.Bar(y=d12.Category, x=d12["Effect after 12 months (pp)"], orientation="h", marker_color="#E07B24"))
    fig3.update_layout(height=420, xaxis_title="change in annual inflation after 12 months (pp)", margin=dict(l=10, r=10, t=10, b=10))
    st.plotly_chart(fig3, width="stretch")

with tab5:
    st.subheader("Rolling-origin backtest: 66 quarterly origins, March 2010 – June 2026")
    st.caption("RMSE of annual inflation forecasts (percentage points), all horizons 1–12 months. Relative RMSE below 1 "
               "beats 'no change'.")
    metric = st.radio("Show", ["rel_RMSE_vs_rw", "RMSE", "RMSE_2021-23 surge", "bias"], horizontal=True,
                      format_func={"rel_RMSE_vs_rw": "relative RMSE", "RMSE": "RMSE (pp)",
                                   "RMSE_2021-23 surge": "RMSE during 2021–23 surge", "bias": "bias (pp)"}.get)
    piv = summ.pivot(index="series", columns="model", values=metric)[["rw", "ar", "sarima", "adl", "ensemble"]]
    piv.index = [LABELS.get(i, i.replace("_bu", " (bottom-up)").replace("food_bev", "Food & bev").replace("food", "Food")) for i in piv.index]
    piv.columns = [MODEL_NAMES[c] for c in piv.columns]
    st.dataframe(piv.style.format("{:.2f}").background_gradient(cmap="RdYlGn_r", axis=1), width="stretch", height=560)
    st.markdown("**Prediction-interval coverage, online test** (intervals from errors already observed at each origin)")
    st.dataframe(cov.rename(columns={"in80": "80% coverage", "in95": "95% coverage", "width80": "80% width (pp)"}).round(3),
                 width="stretch")
