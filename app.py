import re
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Orbit - Data career intelligence", page_icon="🪐", layout="wide")

VI, CY, PK, GD = "#8B7BFF", "#22D3EE", "#FF5FA2", "#FFC857"
SCALE = [[0, "#3A2A9E"], [.4, VI], [.75, CY], [1, GD]]
EXP = ["Entry-level", "Mid-level", "Senior", "Executive"]
SIZE = {"S": "Small", "M": "Medium", "L": "Large"}
K = lambda v: f"${v / 1000:,.0f}K"

st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Unbounded:wght@500;700&family=Manrope:wght@400;600;700&display=swap');
@property --n{syntax:'<integer>';initial-value:0;inherits:false}
html,body,.stApp{font-family:Manrope,system-ui,sans-serif;color:#E8E6FF}
.stApp{background:radial-gradient(55rem 38rem at 8% -8%,#2d1b7acc,transparent),radial-gradient(50rem 36rem at 100% 0,#0b6a86aa,transparent),radial-gradient(46rem 36rem at 55% 115%,#7a1f5a99,transparent),#070617}
.stApp::before{content:"";position:fixed;inset:-25%;z-index:0;pointer-events:none;filter:blur(110px);opacity:.55;
background:conic-gradient(from 0deg,#6a4dff40,#22d3ee26,#ff5fa240,#6a4dff40);animation:spin 60s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
[data-testid="stHeader"]{background:transparent}
.block-container{position:relative;z-index:1;padding-top:2rem;max-width:1500px}
[data-testid="stSidebar"]{background:linear-gradient(180deg,#ffffff0d,#ffffff04);backdrop-filter:blur(22px);border-right:1px solid #ffffff1c}
.glass{background:linear-gradient(135deg,#ffffff16,#ffffff06);border:1px solid #ffffff24;border-radius:22px;
backdrop-filter:blur(18px);box-shadow:0 24px 60px #0007,inset 0 1px 0 #ffffff30}
.hero{padding:2rem 2.2rem;margin-bottom:1.2rem;position:relative;overflow:hidden}
.hero::after{content:"";position:absolute;right:-60px;top:-60px;width:280px;height:280px;border-radius:50%;
background:radial-gradient(circle at 35% 30%,#fff7,#8b7bff 25%,#22d3ee55 55%,transparent 70%);filter:blur(2px);animation:float 9s ease-in-out infinite}
@keyframes float{50%{transform:translate(-18px,16px) scale(1.06)}}
.hero h1{font-family:Unbounded,sans-serif;font-weight:700;font-size:2.6rem;margin:0;letter-spacing:-.02em;
background:linear-gradient(90deg,#fff,#c9c2ff 40%,#7ee8fa);-webkit-background-clip:text;background-clip:text;color:transparent}
.hero p{margin:.4rem 0 0;color:#b9b4e6;max-width:46rem;font-size:1.02rem}
.kpi{padding:1.1rem 1.2rem;transform:perspective(900px) rotateX(0) rotateY(0);transition:transform .45s cubic-bezier(.2,.8,.2,1)}
.kpi:hover{transform:perspective(900px) rotateX(7deg) rotateY(-9deg) translateY(-4px)}
.kpi .lbl{color:#a9a3dd;font-size:.82rem;font-weight:600}
.kpi .val{font-family:Unbounded,sans-serif;font-size:1.85rem;font-weight:700;margin:.25rem 0}
.kpi .note{color:#8f89c9;font-size:.78rem}
.num{counter-reset:n var(--n);animation:cnt 1.5s cubic-bezier(.2,.7,.2,1) forwards}
.num::after{content:counter(n)}
@keyframes cnt{from{--n:0}to{--n:var(--t)}}
.sig{padding:1rem 1.2rem;border-left:3px solid #8b7bff;height:100%}
.sig b{color:#fff}.sig span{color:#bdb8ee;font-size:.92rem}
.chip{display:inline-block;padding:.25rem .8rem;margin:.15rem .25rem .15rem 0;border-radius:99px;font-size:.82rem;font-weight:600;
background:linear-gradient(90deg,#8b7bff55,#22d3ee44);border:1px solid #ffffff33}
.stTabs [data-baseweb="tab-list"]{gap:.4rem;background:#ffffff0a;padding:.35rem;border-radius:16px;border:1px solid #ffffff1a;overflow-x:auto}
.stTabs [data-baseweb="tab"]{border-radius:12px;padding:.45rem 1rem;color:#b9b4e6;font-weight:600}
.stTabs [aria-selected="true"]{background:linear-gradient(90deg,#8b7bff,#22d3ee);color:#08061c!important}
.stTabs [data-baseweb="tab-highlight"],.stTabs [data-baseweb="tab-border"]{display:none}
h2,h3{font-family:Unbounded,sans-serif!important;letter-spacing:-.01em}
.stButton>button,.stDownloadButton>button{border-radius:12px;border:1px solid #ffffff33;background:linear-gradient(90deg,#8b7bff,#22d3ee);color:#08061c;font-weight:700}
[data-testid="stPlotlyChart"]{border-radius:20px;background:#ffffff08;border:1px solid #ffffff17;padding:.4rem}
@media (prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}.num::after{content:counter(n)}}
@media (max-width:760px){.hero h1{font-size:1.8rem}.hero::after{display:none}}
</style>""", unsafe_allow_html=True)


@st.cache_data(show_spinner=False)
def load(src):
    d = pd.read_csv(src)
    d["remote"] = d.work_setting.eq("Remote")
    d["cross_border"] = d.employee_residence.ne(d.company_location)
    d["experience_level"] = pd.Categorical(d.experience_level, EXP, ordered=True)
    return d


def fx(fig, h=430, **kw):
    fig.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", height=h,
                      font=dict(family="Manrope, sans-serif", color="#cfcaf5"), margin=dict(l=10, r=10, t=40, b=10),
                      legend=dict(bgcolor="rgba(0,0,0,0)"), **kw)
    fig.update_xaxes(gridcolor="#ffffff12", zeroline=False)
    fig.update_yaxes(gridcolor="#ffffff12", zeroline=False)
    return fig


def show(fig, h=430, **kw):
    st.plotly_chart(fx(fig, h, **kw))


src = Path(__file__).parent / "jobs_in_data.csv"
src = src if src.exists() else st.file_uploader("Upload jobs_in_data.csv", type="csv")
if src is None:
    st.info("Add jobs_in_data.csv next to app.py, or upload it above.")
    st.stop()
df = load(src)
y0, y1 = int(df.work_year.min()), int(df.work_year.max())
s0, s1 = int(df.salary_in_usd.min()), int(df.salary_in_usd.max())


def reset():
    for k in [k for k in st.session_state if k.startswith("f_")]:
        del st.session_state[k]


with st.sidebar:
    st.markdown("### Filters")
    yr = st.slider("Year", y0, y1, (y0, y1), key="f_yr")
    ex = st.multiselect("Experience", EXP, default=EXP, key="f_ex")
    ws = st.multiselect("Work setting", sorted(df.work_setting.unique()), default=sorted(df.work_setting.unique()), key="f_ws")
    cs = st.multiselect("Company size", list(SIZE), default=list(SIZE), format_func=SIZE.get, key="f_cs")
    cat = st.multiselect("Job category (empty = all)", sorted(df.job_category.unique()), key="f_cat")
    ttl = st.multiselect("Job title (empty = all)", sorted(df.job_title.unique()), key="f_ttl")
    co = st.multiselect("Company country (empty = all)", sorted(df.company_location.unique()), key="f_co")
    sal = st.slider("Salary (USD)", s0, s1, (s0, s1), step=5000, key="f_sal")
    st.button("Reset filters", on_click=reset)

m = df.work_year.between(*yr) & df.experience_level.isin(ex) & df.work_setting.isin(ws) & df.company_size.isin(cs) \
    & df.salary_in_usd.between(*sal)
for col, sel in (("job_category", cat), ("job_title", ttl), ("company_location", co)):
    if sel:
        m &= df[col].isin(sel)
f = df[m]

st.markdown(f"""<div class="glass hero"><h1>Orbit</h1>
<p>Data career intelligence built from {len(df):,} salary records across {df.company_location.nunique()} countries,
{y0} to {y1}. Filter on the left, explore each tab, or just ask a question.</p></div>""", unsafe_allow_html=True)

if f.empty:
    st.warning("No records match these filters. Widen the salary range or clear a filter in the sidebar.")
    st.stop()


def kpi(label, value, prefix="", suffix="", note=""):
    return (f'<div class="glass kpi"><div class="lbl">{label}</div><div class="val">{prefix}'
            f'<span class="num" style="--t:{int(round(value))}"></span>{suffix}</div><div class="note">{note}</div></div>')


med, p90 = f.salary_in_usd.median(), f.salary_in_usd.quantile(.9)
cols = st.columns(5)
for c, h in zip(cols, [
    kpi("Records in view", len(f), note=f"{len(f) / len(df):.0%} of the dataset"),
    kpi("Median salary", med / 1000, "$", "K", "USD per year"),
    kpi("Top 10% start at", p90 / 1000, "$", "K", "90th percentile"),
    kpi("Fully remote", f.remote.mean() * 100, suffix="%", note="share of records"),
    kpi("Cross-border hires", f.cross_border.mean() * 100, suffix="%", note="live and work in different countries"),
]):
    c.markdown(h, unsafe_allow_html=True)
st.write("")

t = st.tabs(["Overview", "Role Galaxy", "World", "Careers", "Salary Lab", "Ask Orbit", "Data"])

# ---------------------------------------------------------------- Overview
with t[0]:
    sig = []
    g = f.groupby("work_setting").salary_in_usd.agg(["median", "size"])
    if {"Remote", "In-person"} <= set(g.index) and g.loc[["Remote", "In-person"], "size"].min() >= 20:
        d = g.loc["Remote", "median"] / g.loc["In-person", "median"] - 1
        sig.append(("Remote pay", f"Remote roles pay a median {abs(d):.0%} {'more' if d > 0 else 'less'} than in-person roles."))
    e = f.groupby("experience_level", observed=True).salary_in_usd.median()
    if {"Entry-level", "Executive"} <= set(e.index):
        sig.append(("Career ladder", f"Executives earn {e['Executive'] / e['Entry-level']:.1f}x the median entry-level salary."))
    gc = f.groupby("job_category").salary_in_usd.agg(["median", "size"]).query("size >= 20")
    if len(gc):
        sig.append(("Best-paid field", f"{gc['median'].idxmax()} leads at a {K(gc['median'].max())} median."))
    gk = f.groupby("company_location").salary_in_usd.agg(["median", "size"]).query("size >= 20")
    if len(gk):
        sig.append(("Best-paid country", f"{gk['median'].idxmax()} leads at a {K(gk['median'].max())} median."))
    yy = f.groupby("work_year").salary_in_usd.agg(["median", "size"]).query("size >= 50")
    if len(yy) >= 2:
        d = yy["median"].iloc[-1] / yy["median"].iloc[-2] - 1
        sig.append(("Year over year", f"Median pay moved {d:+.1%} from {yy.index[-2]} to {yy.index[-1]}."))
    sig.append(("Hottest title", f"{f.job_title.value_counts().index[0]} is the most common role with {f.job_title.value_counts().iloc[0]:,} records."))
    st.markdown("### Signals")
    for row in (sig[:3], sig[3:6]):
        for c, (a, b) in zip(st.columns(3), row):
            c.markdown(f'<div class="glass sig"><b>{a}</b><br><span>{b}</span></div>', unsafe_allow_html=True)
        st.write("")
    a, b = st.columns(2)
    with a:
        fig = px.histogram(f, x="salary_in_usd", nbins=50, color_discrete_sequence=[VI], marginal="box",
                           title="Salary distribution", labels={"salary_in_usd": "USD"})
        fig.add_vline(x=med, line_color=GD, line_dash="dash", annotation_text=f"median {K(med)}")
        show(fig)
    with b:
        tr = f.groupby(["work_year", "experience_level"], observed=True).salary_in_usd.median().reset_index()
        fig = px.line(tr, x="work_year", y="salary_in_usd", color="experience_level", markers=True,
                      category_orders={"experience_level": EXP}, color_discrete_sequence=[CY, VI, PK, GD],
                      title="Median salary by experience over time", labels={"salary_in_usd": "Median USD", "work_year": ""})
        fig.update_xaxes(dtick=1)
        show(fig)
    st.markdown("### Time machine")
    st.caption("Press play to watch each field's median salary change year by year. 2020 and 2021 hold far fewer records.")
    tm = f.groupby(["work_year", "job_category"]).salary_in_usd.median().unstack().fillna(0).stack().reset_index()
    tm.columns = ["Year", "Category", "Median"]
    fig = px.bar(tm.sort_values(["Year", "Median"]), x="Median", y="Category", animation_frame="Year", orientation="h",
                 color="Median", color_continuous_scale=SCALE, range_x=[0, tm.Median.max() * 1.1])
    show(fig, 480)

# ------------------------------------------------------------- Role Galaxy
with t[1]:
    minn = st.slider("Minimum records per role", 5, 100, 15)
    g = f.groupby("job_title").agg(n=("salary_in_usd", "size"), med=("salary_in_usd", "median"), rem=("remote", "mean"),
                                   entry=("experience_level", lambda s: s.isin(EXP[:2]).mean())).reset_index()
    g = g[g.n >= minn]
    if len(g) < 3:
        st.info("Not enough roles at this threshold. Lower the minimum or widen the filters.")
    else:
        st.markdown("### Role galaxy")
        st.caption("Each star is a job title. Drag to rotate. Right is higher pay, up is more remote, depth is hiring volume.")
        ax = dict(backgroundcolor="rgba(0,0,0,0)", gridcolor="#ffffff1f", color="#bdb8ee")
        fig = go.Figure(go.Scatter3d(
            x=g.med, y=g.rem * 100, z=g.n, mode="markers", text=g.job_title,
            marker=dict(size=np.clip(np.sqrt(g.n) * .9, 5, 26), color=g.med, colorscale=SCALE, opacity=.92, line=dict(width=0),
                        colorbar=dict(title="Median USD", thickness=12)),
            hovertemplate="<b>%{text}</b><br>Median $%{x:,.0f}<br>Remote %{y:.0f}%<br>Records %{z}<extra></extra>"))
        fig.update_layout(scene=dict(xaxis=dict(title="Median salary", **ax), yaxis=dict(title="Remote %", **ax),
                                     zaxis=dict(title="Records (log)", type="log", **ax), bgcolor="rgba(0,0,0,0)",
                                     camera=dict(eye=dict(x=1.6, y=-1.5, z=.7))))
        show(fig, 620)
        st.markdown("### Opportunity index")
        st.caption("Set what matters to you. Every role is scored 0 to 100 against all others in view.")
        w = st.columns(4)
        wp, wd, wr, we = (w[0].slider("Pay", 0, 10, 8), w[1].slider("Demand", 0, 10, 5),
                          w[2].slider("Remote-friendly", 0, 10, 5), w[3].slider("Open to juniors", 0, 10, 2))
        r = lambda s: s.rank(pct=True)
        g["score"] = 100 * (wp * r(g.med) + wd * r(g.n) + wr * r(g.rem) + we * r(g.entry)) / max(wp + wd + wr + we, 1)
        top = g.nlargest(12, "score").sort_values("score")
        fig = px.bar(top, x="score", y="job_title", orientation="h", color="score", color_continuous_scale=SCALE,
                     hover_data={"med": ":$,.0f", "n": True, "rem": ":.0%"}, labels={"score": "Score", "job_title": ""})
        show(fig, 460)
        g["cat"] = g.job_title.map(f.groupby("job_title").job_category.agg(lambda s: s.mode().iloc[0]))
        fig = px.treemap(g, path=["cat", "job_title"], values="n", color="med", color_continuous_scale=SCALE,
                         title="Where the jobs are (size) and what they pay (color)")
        show(fig, 520)

# ------------------------------------------------------------------- World
with t[2]:
    c = f.groupby("company_location").salary_in_usd.agg(["median", "size"]).reset_index()
    c = c[c["size"] >= 5]
    if c.empty:
        st.info("Need at least 5 records per country to draw the globe.")
    else:
        st.markdown("### Salary globe")
        st.caption("Median salary by company country (countries with 5+ records). Press Spin to rotate.")
        fig = go.Figure(go.Choropleth(locations=c.company_location, locationmode="country names", z=c["median"],
                                      colorscale=SCALE, marker_line_color="#ffffff55", marker_line_width=.6,
                                      text=c["size"], hovertemplate="<b>%{location}</b><br>Median $%{z:,.0f}<br>%{text} records<extra></extra>",
                                      colorbar=dict(title="Median USD", thickness=12)))
        fig.update_geos(projection_type="orthographic", showocean=True, oceancolor="#0b0a2a", showland=True,
                        landcolor="#1a1747", showcountries=True, countrycolor="#ffffff22", showframe=False,
                        bgcolor="rgba(0,0,0,0)", projection_rotation=dict(lon=-40, lat=15))
        fig.frames = [go.Frame(layout=dict(geo=dict(projection=dict(rotation=dict(lon=l, lat=15))))) for l in range(-180, 180, 6)]
        fig.update_layout(updatemenus=[dict(type="buttons", showactive=False, x=.02, y=.06, buttons=[
            dict(label="Spin", method="animate", args=[None, dict(frame=dict(duration=70, redraw=True), fromcurrent=True,
                                                                  transition=dict(duration=0), mode="immediate")]),
            dict(label="Pause", method="animate", args=[[None], dict(frame=dict(duration=0, redraw=False), mode="immediate")])])])
        show(fig, 640)
    a, b = st.columns(2)
    top = f.groupby("company_location").salary_in_usd.agg(["median", "size"]).query("size >= 20").nlargest(12, "median").reset_index()
    if len(top):
        fig = px.bar(top.sort_values("median"), x="median", y="company_location", orientation="h", color="median",
                     color_continuous_scale=SCALE, title="Best-paid countries (20+ records)", labels={"median": "Median USD", "company_location": ""})
        with a:
            show(fig)
    xb = f.groupby("work_setting").cross_border.mean().mul(100).reset_index()
    fig = px.bar(xb, x="work_setting", y="cross_border", color="work_setting", color_discrete_sequence=[CY, VI, PK],
                 title="Share of workers employed across a border", labels={"cross_border": "% of records", "work_setting": ""})
    with b:
        show(fig)

# ----------------------------------------------------------------- Careers
with t[3]:
    a, b = st.columns(2)
    fig = px.box(f, x="experience_level", y="salary_in_usd", color="experience_level", points=False,
                 category_orders={"experience_level": EXP}, color_discrete_sequence=[CY, VI, PK, GD],
                 title="The career ladder", labels={"salary_in_usd": "USD", "experience_level": ""})
    with a:
        show(fig, 460)
    cs_ = f.groupby(["company_size", "work_setting"]).salary_in_usd.median().reset_index()
    cs_["company_size"] = cs_.company_size.map(SIZE)
    fig = px.bar(cs_, x="company_size", y="salary_in_usd", color="work_setting", barmode="group",
                 color_discrete_sequence=[CY, VI, PK], title="Company size and setting",
                 labels={"salary_in_usd": "Median USD", "company_size": ""})
    with b:
        show(fig, 460)
    pt = f.pivot_table(index="job_category", columns="experience_level", values="salary_in_usd", aggfunc=["median", "size"], observed=True)
    mm = pt["median"].where(pt["size"] >= 5)
    fig = px.imshow(mm, color_continuous_scale=SCALE, aspect="auto", text_auto=".3s",
                    title="Median salary heatmap (blank = fewer than 5 records)")
    show(fig, 480)
    s1_ = f.groupby(["experience_level", "job_category"], observed=True).size().reset_index(name="v")
    s2_ = f.groupby(["job_category", "work_setting"]).size().reset_index(name="v")
    lab = [x for x in EXP if x in set(s1_.experience_level)] + sorted(s1_.job_category.unique()) + sorted(s2_.work_setting.unique())
    ix = {k: i for i, k in enumerate(lab)}
    fig = go.Figure(go.Sankey(node=dict(label=lab, pad=16, thickness=16, color=[VI] * len(lab), line=dict(width=0)),
                              link=dict(source=[ix[x] for x in s1_.experience_level] + [ix[x] for x in s2_.job_category],
                                        target=[ix[x] for x in s1_.job_category] + [ix[x] for x in s2_.work_setting],
                                        value=list(s1_.v) + list(s2_.v), color="rgba(34,211,238,.28)")))
    fig.update_layout(title="Career flow: experience to field to work setting")
    show(fig, 520)

# --------------------------------------------------------------- Salary Lab
with t[4]:
    st.markdown("### What is this profile worth?")
    st.caption("Uses the full dataset, not your sidebar filters. If too few records match, Orbit relaxes the least important criteria and tells you which.")
    c = st.columns(5)
    roles = sorted(df.job_title.unique())
    role = c[0].selectbox("Role", roles, index=roles.index("Data Scientist") if "Data Scientist" in roles else 0)
    lx = c[1].selectbox("Experience", EXP, index=2)
    lw = c[2].selectbox("Setting", sorted(df.work_setting.unique()), index=2)
    ls = c[3].selectbox("Company size", list(SIZE), index=1, format_func=SIZE.get)
    countries = sorted(df.company_location.unique())
    lc = c[4].selectbox("Company country", countries, index=countries.index("United States") if "United States" in countries else 0)
    mine = st.number_input("Your salary in USD (optional)", 0, 1_000_000, 0, step=5000)

    keep = {"company_size": ls, "work_setting": lw, "company_location": lc}
    order, dropped = ["company_size", "work_setting", "company_location"], []
    base = df[(df.job_title == role) & (df.experience_level == lx)]
    sel = lambda d, kp: d[np.logical_and.reduce([d[k] == v for k, v in kp.items()])] if kp else d
    hit = sel(base, keep)
    while len(hit) < 15 and keep:
        k = next(x for x in order if x in keep)
        dropped.append(k)
        keep.pop(k)
        hit = sel(base, keep)
    if len(hit) < 15:
        hit, dropped = df[df.job_title == role], dropped + ["experience_level"]
    q1, q2, q3 = hit.salary_in_usd.quantile([.25, .5, .75])
    conf = "High" if len(hit) >= 100 else "Medium" if len(hit) >= 30 else "Low"
    n1, n2, n3 = st.columns(3)
    n1.markdown(kpi("Typical range", q1 / 1000, "$", f"K to {K(q3)}", "25th to 75th percentile"), unsafe_allow_html=True)
    n2.markdown(kpi("Median", q2 / 1000, "$", "K", f"{len(hit):,} matching records"), unsafe_allow_html=True)
    n3.markdown(f'<div class="glass kpi"><div class="lbl">Confidence</div><div class="val">{conf}</div>'
                f'<div class="note">{"Matched on every criterion" if not dropped else "Relaxed: " + ", ".join(x.replace("_", " ") for x in dropped)}</div></div>',
                unsafe_allow_html=True)
    fig = px.histogram(hit, x="salary_in_usd", nbins=30, color_discrete_sequence=[VI], labels={"salary_in_usd": "USD"})
    for v, nm, col in ((q1, "P25", CY), (q2, "Median", GD), (q3, "P75", CY)):
        fig.add_vline(x=v, line_color=col, line_dash="dash", annotation_text=nm)
    if mine:
        pct = (hit.salary_in_usd <= mine).mean() * 100
        fig.add_vline(x=mine, line_color=PK, line_width=3, annotation_text="You")
        st.success(f"At {K(mine)}, you sit at the {pct:.0f}th percentile of comparable profiles.")
    show(fig, 380)

# --------------------------------------------------------------- Ask Orbit
with t[5]:
    st.markdown("### Ask Orbit")
    st.caption('Try: "remote senior data engineer in canada", "entry level analyst startup", "executive machine learning uk".')
    q = st.text_input("Your question", placeholder="remote senior data scientist in the united states")
    if q:
        ql, rules, chips = f" {q.lower()} ", [], []
        syn = {"remote": ("work_setting", "Remote"), "wfh": ("work_setting", "Remote"), "hybrid": ("work_setting", "Hybrid"),
               "onsite": ("work_setting", "In-person"), "in-person": ("work_setting", "In-person"),
               "junior": ("experience_level", "Entry-level"), "entry": ("experience_level", "Entry-level"),
               "entry-level": ("experience_level", "Entry-level"), "mid": ("experience_level", "Mid-level"),
               "mid-level": ("experience_level", "Mid-level"), "senior": ("experience_level", "Senior"),
               "executive": ("experience_level", "Executive"), "exec": ("experience_level", "Executive"),
               "startup": ("company_size", "S"), "small": ("company_size", "S"), "large": ("company_size", "L"),
               "big": ("company_size", "L"), "usa": ("company_location", "United States"), "us": ("company_location", "United States"),
               "uk": ("company_location", "United Kingdom"), "ml": ("job_category", "Machine Learning and AI"),
               "ai": ("job_category", "Machine Learning and AI")}
        for w_, (c_, v_) in syn.items():
            if re.search(rf"(?<![\w-]){re.escape(w_)}(?![\w-])", ql):
                rules.append((c_, v_))
        for c_ in ("company_location", "job_category"):
            for v_ in df[c_].unique():
                if re.search(rf"(?<!\w){re.escape(v_.lower())}(?!\w)", ql):
                    rules.append((c_, v_))
        titles = sorted(df.job_title.unique(), key=len, reverse=True)
        hit_t = [v_ for v_ in titles if re.search(rf"(?<!\w){re.escape(v_.lower())}s?(?!\w)", ql)]
        if hit_t:
            rules.append(("job_title", hit_t[0]))
        res = df
        for c_, v_ in dict.fromkeys(rules):
            res = res[res[c_] == v_]
            chips.append(SIZE.get(v_, v_) if c_ != "company_size" else f"{SIZE[v_]} company")
        st.markdown("".join(f'<span class="chip">{x}</span>' for x in chips) or "No filters understood.", unsafe_allow_html=True)
        if not chips:
            st.info("Orbit looks for job titles, countries, experience levels, remote or hybrid, and company size. Try adding one.")
        elif res.empty:
            st.warning("That combination has no records. Remove one of the terms above and ask again.")
        else:
            a1, a2, a3 = res.salary_in_usd.quantile([.25, .5, .75])
            diff = res.salary_in_usd.median() / df.salary_in_usd.median() - 1
            x1, x2, x3 = st.columns(3)
            x1.markdown(kpi("Matching records", len(res)), unsafe_allow_html=True)
            x2.markdown(kpi("Median salary", a2 / 1000, "$", "K", f"{abs(diff):.0%} {'above' if diff >= 0 else 'below'} the overall median"), unsafe_allow_html=True)
            x3.markdown(kpi("Typical range", a1 / 1000, "$", f"K to {K(a3)}", "25th to 75th percentile"), unsafe_allow_html=True)
            if len(res) < 15:
                st.caption("Fewer than 15 records match, so treat these numbers as a rough guide.")
            show(px.histogram(res, x="salary_in_usd", nbins=30, color_discrete_sequence=[CY], labels={"salary_in_usd": "USD"}), 340)

# --------------------------------------------------------------------- Data
with t[6]:
    st.markdown("### Data vault")
    st.caption(f"{len(f):,} records match your filters.")
    st.dataframe(f.drop(columns=["remote", "cross_border"]), height=520,
                 column_config={"salary_in_usd": st.column_config.NumberColumn("Salary (USD)", format="$%d"),
                                "salary": st.column_config.NumberColumn("Salary (local)", format="%d")})
    st.download_button("Download filtered CSV", f.drop(columns=["remote", "cross_border"]).to_csv(index=False).encode(),
                       "orbit_filtered.csv", "text/csv")
