# ============================================================
#  SHARK TANK UNIT ECONOMICS & PRICING BENCHMARK ENGINE
#  Senior Commercial Data Analyst | VC Dashboard
#  Single-Cell Google Colab Script — Production Ready
# ============================================================

# ── 0. DEPENDENCIES ─────────────────────────────────────────
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from google.colab import files
import warnings
warnings.filterwarnings('ignore')

np.random.seed(42)

# ============================================================
#  STEP 1 ▸ SIMULATE UNIT ECONOMICS DATA
# ============================================================

N = 200
industries = ['Fashion', 'Cosmetics', 'F&B', 'Electronics', 'Software']

# Industry-specific realistic cost profiles (EGP)
industry_profiles = {
    'Fashion':     dict(cogs_mu=180,  cogs_sd=60,  price_mu=480,  price_sd=120, cac_mu=55,  cac_sd=25),
    'Cosmetics':   dict(cogs_mu=90,   cogs_sd=30,  price_mu=320,  price_sd=80,  cac_mu=65,  cac_sd=30),
    'F&B':         dict(cogs_mu=40,   cogs_sd=15,  price_mu=110,  price_sd=30,  cac_mu=18,  cac_sd=8),
    'Electronics': dict(cogs_mu=550,  cogs_sd=150, price_mu=1100, price_sd=250, cac_mu=130, cac_sd=50),
    'Software':    dict(cogs_mu=20,   cogs_sd=10,  price_mu=299,  price_sd=100, cac_mu=95,  cac_sd=40),
}

rows = []
industry_col = np.random.choice(industries, size=N)

for i, ind in enumerate(industry_col):
    p = industry_profiles[ind]
    cogs  = max(10, np.random.normal(p['cogs_mu'],  p['cogs_sd']))
    price = max(cogs * 1.1, np.random.normal(p['price_mu'], p['price_sd']))
    cac   = max(5,  np.random.normal(p['cac_mu'],  p['cac_sd']))
    rows.append({'Product_ID': f'ST-{i+1:04d}', 'Industry': ind,
                 'Cost_of_Goods_Sold_EGP': round(cogs, 2),
                 'Selling_Price_EGP':      round(price, 2),
                 'Customer_Acquisition_Cost_EGP': round(cac, 2)})

df = pd.DataFrame(rows)

# ── Business Logic Equations ────────────────────────────────
df['Gross_Margin_Pct'] = (
    (df['Selling_Price_EGP'] - df['Cost_of_Goods_Sold_EGP'])
    / df['Selling_Price_EGP']
)
df['Net_Margin_Pct'] = (
    (df['Selling_Price_EGP'] - df['Cost_of_Goods_Sold_EGP']
     - df['Customer_Acquisition_Cost_EGP'])
    / df['Selling_Price_EGP']
)
df['ROAS'] = df['Selling_Price_EGP'] / df['Customer_Acquisition_Cost_EGP']

# ── Target Variable with Noise ──────────────────────────────
def assign_decision(row):
    base = (row['Gross_Margin_Pct'] > 0.65) and (row['Net_Margin_Pct'] > 0.20)
    # 8% noise flip
    if np.random.random() < 0.08:
        base = not base
    return 'Funded' if base else 'Rejected'

df['Shark_Decision'] = df.apply(assign_decision, axis=1)

funded_df   = df[df['Shark_Decision'] == 'Funded']
rejected_df = df[df['Shark_Decision'] == 'Rejected']

print(f"✅ Dataset generated: {len(df)} products  |  "
      f"Funded: {len(funded_df)}  |  Rejected: {len(rejected_df)}")
print(df[['Product_ID','Industry','Gross_Margin_Pct','Net_Margin_Pct',
          'ROAS','Shark_Decision']].head(8).to_string(index=False))

# ============================================================
#  STEP 2 ▸ ANALYTICAL AGGREGATIONS (BENCHMARK TABLE)
# ============================================================

benchmark = funded_df.groupby('Industry').agg(
    Avg_Gross_Margin   = ('Gross_Margin_Pct',              'mean'),
    Avg_Net_Margin     = ('Net_Margin_Pct',                'mean'),
    Avg_COGS           = ('Cost_of_Goods_Sold_EGP',        'mean'),
    Avg_CAC            = ('Customer_Acquisition_Cost_EGP', 'mean'),
    Avg_Selling_Price  = ('Selling_Price_EGP',             'mean'),
    Avg_ROAS           = ('ROAS',                          'mean'),
    Count              = ('Product_ID',                    'count'),
).reset_index()

benchmark['Avg_Net_Profit_Per_Unit'] = (
    benchmark['Avg_Selling_Price']
    - benchmark['Avg_COGS']
    - benchmark['Avg_CAC']
)

print("\n📊 FUNDED STARTUP BENCHMARKS BY INDUSTRY")
print(benchmark.to_string(index=False))

# ── Top-level KPIs ──────────────────────────────────────────
kpi_avg_gm   = funded_df['Gross_Margin_Pct'].mean()
kpi_avg_roas = funded_df['ROAS'].mean()
kpi_avg_cac  = funded_df['Customer_Acquisition_Cost_EGP'].mean()
kpi_funded_pct = len(funded_df) / len(df) * 100

# ============================================================
#  STEP 3 ▸ PLOTLY VISUALIZATIONS
# ============================================================

# ── Color Palette ───────────────────────────────────────────
NEON_GREEN = '#00FF87'
CORAL      = '#FF6B6B'
GOLD       = '#FFD166'
SLATE_BG   = '#0A0F1E'
CARD_BG    = '#0F1729'
GRID_COLOR = '#1E2A42'
TEXT_LIGHT = '#E2E8F0'
TEXT_DIM   = '#64748B'
ACCENT_BLUE= '#38BDF8'

BASE_LAYOUT = dict(
    paper_bgcolor=CARD_BG,
    plot_bgcolor='rgba(0,0,0,0)',
    font=dict(family='IBM Plex Mono, monospace', color=TEXT_LIGHT, size=11),
    margin=dict(l=50, r=30, t=55, b=45),
    xaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR,
               tickfont=dict(color=TEXT_DIM)),
    yaxis=dict(gridcolor=GRID_COLOR, zerolinecolor=GRID_COLOR,
               tickfont=dict(color=TEXT_DIM)),
)

# ─────────────────────────────────────────────────────────────
# CHART 1 ▸ SURVIVAL MATRIX (Scatter)
# ─────────────────────────────────────────────────────────────
fig1 = go.Figure()

for decision, color, symbol in [
    ('Funded',   NEON_GREEN, 'circle'),
    ('Rejected', CORAL,      'x'),
]:
    sub = df[df['Shark_Decision'] == decision]
    fig1.add_trace(go.Scatter(
        x=sub['Gross_Margin_Pct'] * 100,
        y=sub['Net_Margin_Pct']   * 100,
        mode='markers',
        name=decision,
        marker=dict(
            color=color,
            size=8,
            opacity=0.80,
            symbol=symbol,
            line=dict(width=0.5, color='rgba(255,255,255,0.2)')
        ),
        customdata=sub[['Industry', 'ROAS']].values,
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "Gross Margin: %{x:.1f}%<br>"
            "Net Margin: %{y:.1f}%<br>"
            "ROAS: %{customdata[1]:.1f}x<extra></extra>"
        ),
    ))

# Vertical line at 65% GM using add_shape (datetime-safe)
fig1.add_shape(
    type='line',
    x0=65, x1=65, y0=0, y1=1,
    xref='x', yref='paper',
    line=dict(color=GOLD, width=2, dash='dash'),
)
fig1.add_annotation(
    x=65, y=0.97, xref='x', yref='paper',
    text='🦈 The Shark Minimum (65%)',
    showarrow=False,
    font=dict(color=GOLD, size=10, family='IBM Plex Mono, monospace'),
    bgcolor='rgba(10,15,30,0.75)',
    bordercolor=GOLD, borderwidth=1,
    xanchor='left',
)

layout1 = {**BASE_LAYOUT,
    'title': dict(text='⚡ SURVIVAL MATRIX — Gross vs. Net Margin',
                  font=dict(size=14, color=TEXT_LIGHT), x=0.02),
    'xaxis': {**BASE_LAYOUT['xaxis'],
              'title': dict(text='Gross Margin %', font=dict(color=TEXT_DIM)),
              'ticksuffix': '%'},
    'yaxis': {**BASE_LAYOUT['yaxis'],
              'title': dict(text='Net Margin %', font=dict(color=TEXT_DIM)),
              'ticksuffix': '%'},
    'legend': dict(bgcolor='rgba(0,0,0,0)', bordercolor=GRID_COLOR,
                   borderwidth=1, font=dict(color=TEXT_LIGHT)),
}
fig1.update_layout(**layout1)

# ─────────────────────────────────────────────────────────────
# CHART 2 ▸ PRICING BENCHMARK BY INDUSTRY (Grouped Bar)
# ─────────────────────────────────────────────────────────────
fig2 = go.Figure()

bar_specs = [
    ('Avg_COGS',               'Avg COGS',              ACCENT_BLUE),
    ('Avg_CAC',                'Avg CAC (Ad Spend)',     GOLD),
    ('Avg_Net_Profit_Per_Unit','Avg Net Profit / Unit',  NEON_GREEN),
]

for col, label, color in bar_specs:
    fig2.add_trace(go.Bar(
        name=label,
        x=benchmark['Industry'],
        y=benchmark[col].round(1),
        marker=dict(color=color, opacity=0.85,
                    line=dict(width=0, color='rgba(0,0,0,0)')),
        hovertemplate=f'<b>{label}</b><br>%{{x}}: EGP %{{y:,.0f}}<extra></extra>',
    ))

layout2 = {**BASE_LAYOUT,
    'title': dict(text='💰 PRICING BENCHMARK BY INDUSTRY (Funded Startups Only)',
                  font=dict(size=14, color=TEXT_LIGHT), x=0.02),
    'barmode': 'group',
    'bargap': 0.22,
    'bargroupgap': 0.08,
    'xaxis': {**BASE_LAYOUT['xaxis'],
              'title': dict(text='Industry', font=dict(color=TEXT_DIM))},
    'yaxis': {**BASE_LAYOUT['yaxis'],
              'title': dict(text='Amount (EGP)', font=dict(color=TEXT_DIM)),
              'tickprefix': 'EGP '},
    'legend': dict(bgcolor='rgba(0,0,0,0)', bordercolor=GRID_COLOR,
                   borderwidth=1, font=dict(color=TEXT_LIGHT),
                   orientation='h', y=-0.20, x=0.5, xanchor='center'),
}
fig2.update_layout(**layout2)

# ─────────────────────────────────────────────────────────────
# CHART 3 ▸ ROAS GAUGE
# ─────────────────────────────────────────────────────────────
gauge_max   = round(kpi_avg_roas * 2, 0)
gauge_value = round(kpi_avg_roas, 2)

fig3 = go.Figure(go.Indicator(
    mode='gauge+number+delta',
    value=gauge_value,
    delta=dict(reference=5.0, increasing=dict(color=NEON_GREEN),
               decreasing=dict(color=CORAL),
               font=dict(size=14, family='IBM Plex Mono, monospace')),
    number=dict(suffix='x', font=dict(size=36, color=NEON_GREEN,
                                       family='IBM Plex Mono, monospace')),
    title=dict(text='📡 Avg ROAS to Survive the Tank',
               font=dict(size=13, color=TEXT_LIGHT,
                         family='IBM Plex Mono, monospace')),
    gauge=dict(
        axis=dict(range=[0, gauge_max], tickwidth=1,
                  tickcolor=TEXT_DIM,
                  tickfont=dict(color=TEXT_DIM, size=9)),
        bar=dict(color=NEON_GREEN, thickness=0.30),
        bgcolor='rgba(0,0,0,0)',
        borderwidth=0,
        steps=[
            dict(range=[0, gauge_max * 0.35],       color='rgba(255,107,107,0.20)'),
            dict(range=[gauge_max * 0.35, gauge_max * 0.65], color='rgba(255,209,102,0.15)'),
            dict(range=[gauge_max * 0.65, gauge_max],color='rgba(0,255,135,0.12)'),
        ],
        threshold=dict(
            line=dict(color=GOLD, width=3),
            thickness=0.85,
            value=5.0,
        ),
    ),
))

fig3.update_layout(
    paper_bgcolor=CARD_BG,
    plot_bgcolor='rgba(0,0,0,0)',
    font=dict(family='IBM Plex Mono, monospace', color=TEXT_LIGHT),
    margin=dict(l=30, r=30, t=60, b=30),
    height=300,
)

# ============================================================
#  STEP 4 ▸ ASSEMBLE HTML DASHBOARD
# ============================================================

html_chart1 = fig1.to_html(full_html=False, include_plotlyjs='cdn',
                             config={'displayModeBar': False})
html_chart2 = fig2.to_html(full_html=False, include_plotlyjs=False,
                             config={'displayModeBar': False})
html_chart3 = fig3.to_html(full_html=False, include_plotlyjs=False,
                             config={'displayModeBar': False})

# ── Benchmark Table HTML ────────────────────────────────────
def build_table_rows(bdf):
    rows_html = ''
    for _, r in bdf.iterrows():
        rows_html += f"""
        <tr>
          <td class="ind">{r['Industry']}</td>
          <td>{r['Avg_Gross_Margin']:.1%}</td>
          <td>{r['Avg_Net_Margin']:.1%}</td>
          <td>EGP {r['Avg_COGS']:.0f}</td>
          <td>EGP {r['Avg_CAC']:.0f}</td>
          <td class="profit">EGP {r['Avg_Net_Profit_Per_Unit']:.0f}</td>
          <td class="roas">{r['Avg_ROAS']:.1f}x</td>
          <td>{int(r['Count'])}</td>
        </tr>"""
    return rows_html

table_rows = build_table_rows(benchmark)

# ── Full HTML ───────────────────────────────────────────────
html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>🦈 Shark Tank — Unit Economics & Pricing Benchmark Engine</title>
<link href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@300;400;500;600;700&family=DM+Sans:wght@300;400;500;600;700&display=swap" rel="stylesheet"/>
<style>
  :root {{
    --bg:        #0A0F1E;
    --card:      #0F1729;
    --card2:     #131E35;
    --border:    #1E2A42;
    --green:     #00FF87;
    --coral:     #FF6B6B;
    --gold:      #FFD166;
    --blue:      #38BDF8;
    --text:      #E2E8F0;
    --dim:       #64748B;
    --mono:      'IBM Plex Mono', monospace;
    --sans:      'DM Sans', sans-serif;
  }}

  * {{ box-sizing: border-box; margin: 0; padding: 0; }}

  body {{
    background: var(--bg);
    color: var(--text);
    font-family: var(--sans);
    min-height: 100vh;
  }}

  /* ── Scanline texture overlay ── */
  body::before {{
    content: '';
    position: fixed; inset: 0;
    background: repeating-linear-gradient(
      0deg,
      rgba(0,0,0,0.04) 0px,
      rgba(0,0,0,0.04) 1px,
      transparent 1px,
      transparent 3px
    );
    pointer-events: none;
    z-index: 0;
  }}

  .wrapper {{
    position: relative; z-index: 1;
    max-width: 1440px;
    margin: 0 auto;
    padding: 32px 28px 60px;
  }}

  /* ── HEADER ── */
  header {{
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    margin-bottom: 36px;
    padding-bottom: 24px;
    border-bottom: 1px solid var(--border);
  }}
  .header-left h1 {{
    font-family: var(--mono);
    font-size: 22px;
    font-weight: 700;
    color: var(--green);
    letter-spacing: -0.5px;
    margin-bottom: 4px;
  }}
  .header-left h1 span {{ color: var(--text); }}
  .header-left p {{
    font-family: var(--mono);
    font-size: 11px;
    color: var(--dim);
    letter-spacing: 0.8px;
    text-transform: uppercase;
  }}
  .badge {{
    font-family: var(--mono);
    font-size: 10px;
    padding: 4px 12px;
    border-radius: 20px;
    border: 1px solid var(--border);
    color: var(--dim);
    letter-spacing: 1px;
    text-transform: uppercase;
    margin-top: 8px;
  }}

  /* ── KPI CARDS ── */
  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 16px;
    margin-bottom: 28px;
  }}
  .kpi-card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 20px 22px;
    position: relative;
    overflow: hidden;
    transition: border-color 0.3s;
  }}
  .kpi-card:hover {{ border-color: var(--green); }}
  .kpi-card::before {{
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
  }}
  .kpi-card.green::before  {{ background: var(--green); }}
  .kpi-card.coral::before  {{ background: var(--coral); }}
  .kpi-card.gold::before   {{ background: var(--gold); }}
  .kpi-card.blue::before   {{ background: var(--blue); }}

  .kpi-label {{
    font-family: var(--mono);
    font-size: 9px;
    text-transform: uppercase;
    letter-spacing: 1.2px;
    color: var(--dim);
    margin-bottom: 10px;
  }}
  .kpi-value {{
    font-family: var(--mono);
    font-size: 32px;
    font-weight: 700;
    line-height: 1;
    margin-bottom: 6px;
  }}
  .kpi-card.green  .kpi-value {{ color: var(--green); }}
  .kpi-card.coral  .kpi-value {{ color: var(--coral); }}
  .kpi-card.gold   .kpi-value {{ color: var(--gold); }}
  .kpi-card.blue   .kpi-value {{ color: var(--blue); }}

  .kpi-sub {{
    font-size: 11px;
    color: var(--dim);
  }}

  /* ── CHART GRID ── */
  .chart-grid-2col {{
    display: grid;
    grid-template-columns: 2fr 1fr;
    gap: 20px;
    margin-bottom: 20px;
  }}
  .chart-full {{ margin-bottom: 20px; }}

  .chart-card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    overflow: hidden;
    padding: 4px;
  }}

  /* ── BENCHMARK TABLE ── */
  .section-label {{
    font-family: var(--mono);
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: var(--dim);
    margin-bottom: 12px;
  }}
  .table-card {{
    background: var(--card);
    border: 1px solid var(--border);
    border-radius: 14px;
    overflow: hidden;
    margin-bottom: 20px;
  }}
  .table-header {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 16px 20px;
    border-bottom: 1px solid var(--border);
  }}
  .table-title {{
    font-family: var(--mono);
    font-size: 12px;
    font-weight: 600;
    color: var(--green);
    text-transform: uppercase;
    letter-spacing: 1px;
  }}
  .table-tag {{
    font-family: var(--mono);
    font-size: 9px;
    color: var(--dim);
    border: 1px solid var(--border);
    padding: 3px 10px;
    border-radius: 20px;
    text-transform: uppercase;
    letter-spacing: 0.8px;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-family: var(--mono);
    font-size: 12px;
  }}
  thead th {{
    background: var(--card2);
    padding: 11px 16px;
    text-align: right;
    font-size: 9px;
    text-transform: uppercase;
    letter-spacing: 1px;
    color: var(--dim);
    border-bottom: 1px solid var(--border);
  }}
  thead th:first-child {{ text-align: left; }}
  tbody tr {{
    border-bottom: 1px solid rgba(30,42,66,0.6);
    transition: background 0.15s;
  }}
  tbody tr:hover {{ background: rgba(255,255,255,0.02); }}
  tbody tr:last-child {{ border-bottom: none; }}
  tbody td {{
    padding: 11px 16px;
    text-align: right;
    color: var(--text);
  }}
  tbody td.ind {{
    text-align: left;
    font-weight: 600;
    color: var(--text);
  }}
  tbody td.profit {{ color: var(--green); font-weight: 600; }}
  tbody td.roas   {{ color: var(--gold);  font-weight: 600; }}

  /* ── FOOTER ── */
  footer {{
    border-top: 1px solid var(--border);
    padding-top: 20px;
    margin-top: 8px;
    display: flex;
    justify-content: space-between;
    align-items: center;
  }}
  footer span {{
    font-family: var(--mono);
    font-size: 10px;
    color: var(--dim);
    letter-spacing: 0.5px;
  }}
  .dot-green {{ display: inline-block; width: 7px; height: 7px;
                border-radius: 50%; background: var(--green);
                margin-right: 6px; animation: pulse 2s infinite; }}
  @keyframes pulse {{
    0%,100% {{ opacity: 1; }} 50% {{ opacity: 0.3; }}
  }}
</style>
</head>
<body>
<div class="wrapper">

  <!-- HEADER -->
  <header>
    <div class="header-left">
      <h1>🦈 <span>SHARK TANK</span> // UNIT ECONOMICS ENGINE</h1>
      <p>Pricing Benchmark Intelligence · VC-Grade Analytics Platform · Egypt MENA Market</p>
    </div>
    <div style="text-align:right">
      <div class="badge">n = {N} Pitches Analyzed</div>
      <div class="badge" style="margin-top:6px; color:var(--green); border-color:var(--green)">
        <span class="dot-green"></span>LIVE SIMULATION
      </div>
    </div>
  </header>

  <!-- KPI CARDS -->
  <div class="kpi-grid">
    <div class="kpi-card green">
      <div class="kpi-label">Avg Funded Gross Margin</div>
      <div class="kpi-value">{kpi_avg_gm:.1%}</div>
      <div class="kpi-sub">Minimum threshold → 65.0%</div>
    </div>
    <div class="kpi-card gold">
      <div class="kpi-label">Target ROAS Benchmark</div>
      <div class="kpi-value">{kpi_avg_roas:.1f}x</div>
      <div class="kpi-sub">Return on Ad Spend · Funded cohort</div>
    </div>
    <div class="kpi-card coral">
      <div class="kpi-label">Avg Ad Cost per Unit (CAC)</div>
      <div class="kpi-value">EGP {kpi_avg_cac:.0f}</div>
      <div class="kpi-sub">Customer Acquisition Cost · Funded</div>
    </div>
    <div class="kpi-card blue">
      <div class="kpi-label">Overall Funding Rate</div>
      <div class="kpi-value">{kpi_funded_pct:.1f}%</div>
      <div class="kpi-sub">{len(funded_df)} funded / {N} total pitches</div>
    </div>
  </div>

  <!-- CHART ROW 1: Scatter full-width -->
  <div class="chart-full">
    <div class="chart-card">
      {html_chart1}
    </div>
  </div>

  <!-- CHART ROW 2: Bar + Gauge side-by-side -->
  <div class="chart-grid-2col">
    <div class="chart-card">{html_chart2}</div>
    <div class="chart-card">{html_chart3}</div>
  </div>

  <!-- BENCHMARK TABLE -->
  <p class="section-label">📋 Industry Benchmark Intelligence — Funded Cohort Only</p>
  <div class="table-card">
    <div class="table-header">
      <span class="table-title">Unit Economics by Industry</span>
      <span class="table-tag">Funded Startups · Benchmark Reference</span>
    </div>
    <table>
      <thead>
        <tr>
          <th>Industry</th>
          <th>Gross Margin</th>
          <th>Net Margin</th>
          <th>Avg COGS</th>
          <th>Avg CAC</th>
          <th>Net Profit/Unit</th>
          <th>Avg ROAS</th>
          <th>Count</th>
        </tr>
      </thead>
      <tbody>
        {table_rows}
      </tbody>
    </table>
  </div>

  <!-- FOOTER -->
  <footer>
    <span>🦈 Shark Tank Unit Economics Engine · Built with Python + Plotly</span>
    <span>Senior Commercial Data Analyst Portfolio · MENA Market Intelligence</span>
  </footer>

</div>
</body>
</html>"""

# ── Save & Download ──────────────────────────────────────────
OUTPUT_FILE = 'Pricing_Benchmark_Dashboard.html'
with open(OUTPUT_FILE, 'w', encoding='utf-8') as f:
    f.write(html_content)

print(f"\n✅ Dashboard saved → {OUTPUT_FILE}")
print(f"   File size: {len(html_content)/1024:.1f} KB")
print("\n📥 Downloading...")
files.download(OUTPUT_FILE)
print("✅ Done! Open the HTML file in any browser for the full interactive dashboard.")
