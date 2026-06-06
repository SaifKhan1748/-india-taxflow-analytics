import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go

# ── Page config ─────────────────────────────────────────────────────────────
st.set_page_config(page_title="India TaxFlow Analytics", page_icon="🇮🇳", layout="wide")

st.markdown("""
<style>
    .stApp { background-color: #f8f9fa; }
    .block-container { padding-top: 1.5rem; }
    h1 { color: #1a1a2e; }
    h2, h3 { color: #16213e; }
    .metric-box {
        background: white;
        border-left: 4px solid #FF6B35;
        padding: 12px 16px;
        border-radius: 6px;
        margin: 6px 0;
        box-shadow: 0 1px 4px rgba(0,0,0,0.07);
    }
    .insight-box {
        background: #fff8f0;
        border-left: 4px solid #2196F3;
        padding: 10px 14px;
        border-radius: 4px;
        margin-top: 8px;
        font-size: 0.9rem;
    }
</style>
""", unsafe_allow_html=True)

# ── Load data ────────────────────────────────────────────────────────────────
@st.cache_data
def load_data():
    tax = pd.read_csv('cleaned_tax_revenue.csv')
    taxpayers = pd.read_csv('cleaned_taxpayers.csv')
    exp = pd.read_csv('cleaned_expenditure.csv')
    exp['year'] = exp['year'].astype(int)          # fix: ensure year is int not string
    states = pd.read_csv('cleaned_state_data.csv')
    clusters = pd.read_csv('state_clusters.csv')
    parl = pd.read_csv('cleaned_parliament.csv')
    return tax, taxpayers, exp, states, clusters, parl

try:
    tax, taxpayers, exp, states, clusters, parl = load_data()
    data_loaded = True
except:
    data_loaded = False
    st.warning("Run the notebook first to generate cleaned CSV files.")
    st.stop()

# ── Sidebar navigation ───────────────────────────────────────────────────────
st.sidebar.title("🇮🇳 India TaxFlow")
st.sidebar.markdown("*Where does tax money go?*")
page = st.sidebar.radio("Navigate", [
    "Overview",
    "Tax Revenue",
    "Who Pays Tax?",
    "Expenditure",
    "State Analysis",
    "Parliament Cost",
    "Impact Calculator"
])
st.sidebar.markdown("---")
st.sidebar.markdown("Data: Union Budget, IT Dept, GST Network, RBI")

# ══════════════════════════════════════════════════════════════════════════════
if page == "Overview":
    st.title("India TaxFlow Analytics")
    st.markdown("**Turning government budget data into citizen-readable insights.**")
    st.markdown("---")

    latest = tax.iloc[-1]
    prev = tax.iloc[-2]

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.metric("Total Revenue", f"₹{latest['total_revenue_cr']/1e5:.1f}L Cr",
                  f"{latest['revenue_growth_pct']:.1f}% YoY")
    with c2:
        st.metric("Fiscal Deficit", f"₹{latest['fiscal_deficit_cr']/1e5:.1f}L Cr",
                  f"{latest['deficit_to_gdp_pct']:.1f}% of GDP")
    with c3:
        st.metric("Tax-to-GDP Ratio", f"{latest['tax_to_gdp_pct']:.1f}%")
    with c4:
        tp_latest = taxpayers.dropna(subset=['taxpayer_pct_of_population']).iloc[-1]
        st.metric("% Indians Pay Tax", f"{tp_latest['taxpayer_pct_of_population']:.1f}%",
                  "of total population")

    st.markdown("---")

    # Sankey flow
    st.subheader("Where Does Every Rupee Go?")
    rev = latest['total_revenue_cr']
    it = latest['income_tax_cr']
    ct = latest['corporate_tax_cr']
    gst = latest['gst_cr']
    cust = latest['customs_duty_cr']
    exc = latest['excise_duty_cr']
    deficit = latest['fiscal_deficit_cr']
    state_share = rev * 0.41  # 41% devolution per FC recommendations
    central_share = rev - state_share
    defence = exp[(exp['year'] == 2022) & (exp['ministry'] == 'Defence')]['actual_spent_cr'].sum() if 2022 in exp['year'].values else central_share * 0.2
    social = central_share * 0.25
    infra = central_share * 0.20
    admin = central_share * 0.10
    other = central_share * 0.25

    fig = go.Figure(go.Sankey(
        node=dict(
            label=["Citizens & Business","Income Tax","Corporate Tax","GST","Customs+Excise",
                   "Govt Revenue Pool","State Transfers","Central Govt","Defence","Social Sector",
                   "Infrastructure","Administration","Other Schemes"],
            color=["#90CAF9","#1565C0","#1976D2","#FF6F00","#F57C00",
                   "#2E7D32","#558B2F","#C62828","#B71C1C","#6A1B9A","#1565C0","#E65100","#827717"],
            pad=20, thickness=20
        ),
        link=dict(
            source=[0,0,0,0, 1,2,3,4, 5,5, 7,7,7,7,7],
            target=[1,2,3,4, 5,5,5,5, 6,7, 8,9,10,11,12],
            value=[it, ct, gst, cust+exc,
                   it, ct, gst, cust+exc,
                   state_share, central_share,
                   central_share*0.2, central_share*0.25, central_share*0.2,
                   central_share*0.1, central_share*0.25],
            color="rgba(100,100,200,0.3)"
        )
    ))
    fig.update_layout(height=450, font_size=11, paper_bgcolor='rgba(0,0,0,0)',
                      title=f"India Revenue Flow — {latest['year']} (₹ Crore)")
    st.plotly_chart(fig, use_container_width=True)

    st.markdown('<div class="insight-box">💡 41% of all central tax revenue is transferred to states via devolution. The remaining 59% funds central schemes, defence, and administration.</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
elif page == "Tax Revenue":
    st.title("Tax Revenue Analytics")
    st.markdown("**Business Question:** How has India's tax collection grown, and what drives it?")

    year_range = st.slider("Select Year Range", 2006, 2024, (2010, 2024))
    filtered = tax[tax['year'].str[:4].astype(int).between(year_range[0], year_range[1])]

    tab1, tab2, tab3 = st.tabs(["Trend", "Composition", "Growth"])

    with tab1:
        fig = px.line(filtered, x='year',
                      y=['income_tax_cr','corporate_tax_cr','gst_cr','customs_duty_cr'],
                      labels={'value':'₹ Crore','variable':'Source'},
                      title="Tax Revenue by Source Over Time",
                      markers=True)
        fig.update_layout(paper_bgcolor='white', plot_bgcolor='#fafafa')
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('<div class="insight-box">💡 GST (introduced 2017) now rivals corporate tax. It broadened the tax base from formal sector only to all consumption.</div>', unsafe_allow_html=True)

    with tab2:
        latest = filtered.iloc[-1]
        comp = {'Income Tax': latest['income_tax_cr'], 'Corporate Tax': latest['corporate_tax_cr'],
                'GST': latest['gst_cr'], 'Customs': latest['customs_duty_cr'],
                'Excise': latest['excise_duty_cr'], 'Non-Tax': latest['non_tax_revenue_cr']}
        fig = px.pie(values=list(comp.values()), names=list(comp.keys()),
                     title=f"Revenue Mix — {latest['year']}", hole=0.4,
                     color_discrete_sequence=px.colors.qualitative.Set2)
        fig.update_layout(paper_bgcolor='white')
        st.plotly_chart(fig, use_container_width=True)

    with tab3:
        growth_data = filtered[['year','revenue_growth_pct','tax_to_gdp_pct']].dropna()
        fig = go.Figure()
        fig.add_bar(x=growth_data['year'], y=growth_data['revenue_growth_pct'],
                    name='YoY Growth %', marker_color='steelblue')
        fig.add_scatter(x=growth_data['year'], y=growth_data['tax_to_gdp_pct'],
                       mode='lines+markers', name='Tax-to-GDP %',
                       yaxis='y2', line=dict(color='orange', width=2))
        fig.update_layout(yaxis2=dict(overlaying='y', side='right'),
                         paper_bgcolor='white', plot_bgcolor='#fafafa',
                         title="Revenue Growth vs Tax-to-GDP Ratio")
        st.plotly_chart(fig, use_container_width=True)

        n = len(filtered) - 1
        cagr = ((filtered['total_revenue_cr'].iloc[-1] / filtered['total_revenue_cr'].iloc[0]) ** (1/n) - 1) * 100
        st.metric("CAGR (selected period)", f"{cagr:.1f}%")
        st.markdown('<div class="insight-box">💡 India\'s tax CAGR (~14%) consistently beats nominal GDP growth — the tax system is becoming more efficient over time.</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
elif page == "Who Pays Tax?":
    st.title("Who Pays Tax in India?")
    st.markdown("**Only a small fraction of India's population contributes income tax.**")

    tp = taxpayers.dropna(subset=['taxpayer_pct_of_population','itr_filed_lakh'])

    c1, c2, c3 = st.columns(3)
    latest_tp = tp.iloc[-1]
    c1.metric("ITR Filed (latest)", f"{latest_tp['itr_filed_lakh']:.1f}L")
    c2.metric("Actual Payers", f"{latest_tp.get('actual_taxpayers_lakh', 'N/A')}L")
    c3.metric("% of Population", f"{latest_tp['taxpayer_pct_of_population']:.1f}%")

    fig = px.area(tp, x='year', y=['itr_filed_lakh','actual_taxpayers_lakh'],
                  title="ITR Filed vs Actual Taxpayers (Lakh)",
                  labels={'value':'Lakh','variable':''},
                  color_discrete_sequence=['#1976D2','#FF6B35'])
    fig.update_layout(paper_bgcolor='white', plot_bgcolor='#fafafa')
    st.plotly_chart(fig, use_container_width=True)

    # Income distribution (2023)
    st.subheader("Income Slab Distribution")
    slabs = {'Below ₹2.5L (No Tax)': 50, '₹2.5L–5L (5%)': 23.5,
             '₹5L–10L (20%)': 15, 'Above ₹10L (30%)': 11.5}
    fig2 = px.bar(x=list(slabs.keys()), y=list(slabs.values()),
                  color=list(slabs.values()), color_continuous_scale='RdYlGn_r',
                  labels={'x':'Income Slab','y':'% of Filers'},
                  title="How Tax Filers Are Distributed Across Income Slabs")
    fig2.update_layout(paper_bgcolor='white', showlegend=False)
    st.plotly_chart(fig2, use_container_width=True)

    st.markdown('<div class="insight-box">💡 50% of all filers pay zero tax (below ₹2.5L). India\'s income tax essentially rests on ~3% of the population. Widening the tax base matters more than raising rates.</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
elif page == "Expenditure":
    st.title("Government Expenditure Analytics")
    st.markdown("**Where is taxpayer money actually spent — and how efficiently?**")

    year_filter = st.selectbox("Select Year", sorted(exp['year'].unique(), reverse=True))
    exp_year = exp[exp['year'] == year_filter]

    c1, c2 = st.columns(2)
    with c1:
        fig = px.bar(exp_year.sort_values('budget_allocated_cr'),
                     x='budget_allocated_cr', y='ministry',
                     title=f"Budget Allocation by Ministry — {year_filter}",
                     labels={'budget_allocated_cr':'₹ Crore','ministry':''},
                     color='category',
                     color_discrete_sequence=px.colors.qualitative.Pastel)
        fig.update_layout(paper_bgcolor='white')
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        util_data = exp_year.dropna(subset=['utilization_pct'])
        colors = ['#e74c3c' if v < 90 else '#2ecc71' for v in util_data['utilization_pct']]
        fig2 = px.bar(util_data.sort_values('utilization_pct'),
                      x='utilization_pct', y='ministry',
                      title=f"Budget Utilization % — {year_filter} (Red < 90%)",
                      labels={'utilization_pct':'Utilization %','ministry':''},
                      color='utilization_pct',
                      color_continuous_scale='RdYlGn',
                      range_color=[75, 100])
        fig2.update_layout(paper_bgcolor='white')
        st.plotly_chart(fig2, use_container_width=True)

    # Unspent money calculation
    exp_year2 = exp_year.dropna(subset=['actual_spent_cr'])
    unspent = (exp_year2['budget_allocated_cr'] - exp_year2['actual_spent_cr']).sum()
    st.markdown(f'<div class="insight-box">💡 In {year_filter}, approximately ₹{unspent:,.0f} Crore was allocated but not spent. That is money that could have funded schools, hospitals, or roads.</div>', unsafe_allow_html=True)

    # Category treemap
    cat_data = exp[exp['year'].astype(int) >= 2020].groupby('category')['actual_spent_cr'].sum().reset_index()
    fig3 = px.treemap(cat_data, path=['category'], values='actual_spent_cr',
                      title="Expenditure by Category (2020–2022)",
                      color='actual_spent_cr', color_continuous_scale='Blues')
    fig3.update_layout(paper_bgcolor='white')
    st.plotly_chart(fig3, use_container_width=True)

# ══════════════════════════════════════════════════════════════════════════════
elif page == "State Analysis":
    st.title("State Funding & Development Analysis")
    st.markdown("**Are funds distributed fairly? Do states that earn more get more back?**")

    tab1, tab2 = st.tabs(["Contribution vs Transfer", "Development Clusters"])

    with tab1:
        s = states.dropna(subset=['gst_collection_2022_cr','central_transfer_2022_cr'])
        fig = px.scatter(s, x='gst_collection_2022_cr', y='central_transfer_2022_cr',
                         text='state', size='population_2021_cr',
                         color='transfer_to_collection_ratio',
                         color_continuous_scale='RdYlGn_r',
                         labels={'gst_collection_2022_cr':'GST Collected (₹ Cr)',
                                 'central_transfer_2022_cr':'Central Transfer (₹ Cr)'},
                         title="State GST Contribution vs Central Transfer (size = population)")
        fig.add_shape(type='line', x0=0, y0=0,
                      x1=s['gst_collection_2022_cr'].max(), y1=s['gst_collection_2022_cr'].max(),
                      line=dict(dash='dash', color='gray'))
        fig.update_traces(textposition='top center', textfont_size=9)
        fig.update_layout(paper_bgcolor='white')
        st.plotly_chart(fig, use_container_width=True)
        st.markdown('<div class="insight-box">💡 Points above the diagonal line = states that receive MORE than they contribute. This is intentional redistribution — but the scale reveals structural economic imbalances.</div>', unsafe_allow_html=True)

    with tab2:
        try:
            cluster_data = pd.read_csv('state_clusters.csv')
            color_map = {'Advanced':'#2ecc71','Developing':'#e74c3c','Emerging':'#f39c12'}
            fig = px.bar(cluster_data.sort_values('per_capita_income_rs'),
                         x='per_capita_income_rs', y='state',
                         color='development_stage', color_discrete_map=color_map,
                         title="State Development Classification (KMeans Clustering)",
                         labels={'per_capita_income_rs':'Per Capita Income (₹)','state':''})
            fig.update_layout(paper_bgcolor='white')
            st.plotly_chart(fig, use_container_width=True)

            st.subheader("Cluster Summary")
            for stage in ['Advanced','Emerging','Developing']:
                group = cluster_data[cluster_data['development_stage'] == stage]
                st.markdown(f"**{stage} ({len(group)} states):** {', '.join(group['state'].tolist())}")
        except:
            st.info("Run the notebook to generate state_clusters.csv")

# ══════════════════════════════════════════════════════════════════════════════
elif page == "Parliament Cost":
    st.title("Parliament & Governance Cost")
    st.markdown("**What does running Indian democracy cost per year?**")

    latest_p = parl.iloc[-2]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Lok Sabha MPs", int(latest_p['total_lok_sabha_mps']))
    c2.metric("Rajya Sabha MPs", int(latest_p['total_rajya_sabha_mps']))
    c3.metric("MP Monthly Salary", f"₹{latest_p['mp_salary_pm_rs']:,.0f}")
    c4.metric("Parliament Running Cost", f"₹{latest_p['parliament_running_cost_cr']:,.0f} Cr/yr")

    total_mps = latest_p['total_lok_sabha_mps'] + latest_p['total_rajya_sabha_mps']
    mp_salary_total = total_mps * latest_p['mp_salary_pm_rs'] * 12 / 1e7
    csdf_total = latest_p['total_lok_sabha_mps'] * latest_p['mp_constituency_fund_cr']

    cost_breakdown = {
        'MP Salaries': mp_salary_total,
        'Constituency Dev Fund': csdf_total,
        'Parliament Running Cost': latest_p['parliament_running_cost_cr']
    }
    fig = px.pie(values=list(cost_breakdown.values()), names=list(cost_breakdown.keys()),
                 title=f"Parliament Annual Cost Breakdown — {latest_p['year']}",
                 hole=0.35, color_discrete_sequence=['#1976D2','#FF6B35','#43A047'])
    fig.update_layout(paper_bgcolor='white')
    st.plotly_chart(fig, use_container_width=True)

    # Session days trend
    parl_clean = parl.dropna(subset=['parliament_session_days'])
    fig2 = go.Figure()
    fig2.add_bar(x=parl_clean['year'], y=parl_clean['parliament_session_days'],
                 name='Session Days', marker_color='steelblue')
    fig2.add_scatter(x=parl_clean['year'], y=parl_clean['bills_passed'],
                    mode='lines+markers', name='Bills Passed',
                    yaxis='y2', line=dict(color='orange'))
    fig2.update_layout(yaxis2=dict(overlaying='y', side='right', title='Bills Passed'),
                      title="Parliament Session Days vs Bills Passed",
                      paper_bgcolor='white', plot_bgcolor='#fafafa')
    st.plotly_chart(fig2, use_container_width=True)

    cost_per_day = latest_p['parliament_running_cost_cr'] / latest_p['parliament_session_days']
    st.markdown(f'<div class="insight-box">💡 Parliament costs ₹{cost_per_day:.1f} Crore per session day. Productivity (bills passed per day, questions answered) is a measurable public KPI that\'s currently not tracked officially.</div>', unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
elif page == "Impact Calculator":
    st.title("Impact Calculator")
    st.markdown("**What development can a given amount of tax money actually buy?**")

    amount = st.number_input("Enter amount (₹ Crore)", min_value=100, max_value=500000,
                             value=5000, step=500)

    project_costs = {
        'Primary School': 0.5,
        'Government Hospital (50 beds)': 25,
        'Highway (1 km)': 10,
        'IIT Campus': 3000,
        'Metro Line (1 km)': 300,
        'Rural Health Sub-center': 0.8,
        'Government College': 50,
        'Small Airport': 800,
        'Community Water Project': 2,
        'Rural Road (1 km)': 1.2
    }

    results = {k: int(amount / v) for k, v in project_costs.items()}
    df_results = pd.DataFrame({'Project': results.keys(), 'Count': results.values()})
    df_results = df_results[df_results['Count'] > 0].sort_values('Count', ascending=True)

    fig = px.bar(df_results, x='Count', y='Project',
                 title=f"What ₹{amount:,} Crore Can Build",
                 color='Count', color_continuous_scale='Viridis',
                 labels={'Count': 'Number of Units', 'Project': ''})
    fig.update_layout(paper_bgcolor='white', showlegend=False)
    st.plotly_chart(fig, use_container_width=True)

    # Contextual comparison
    st.subheader("In Context")
    defence_unspent = exp[exp['ministry'] == 'Defence'].assign(
        unspent=lambda d: d['budget_allocated_cr'] - d['actual_spent_cr'].fillna(0)
    )['unspent'].sum()

    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="metric-box"><b>Multi-year Defence Unspent Budget</b><br>'
                   f'₹{defence_unspent:,.0f} Crore = {int(defence_unspent/project_costs["Primary School"]):,} schools</div>',
                   unsafe_allow_html=True)
    with col2:
        parl_cost = parl['parliament_running_cost_cr'].mean()
        st.markdown('<div class="metric-box"><b>Annual Parliament Running Cost</b><br>'
                   f'₹{parl_cost:,.0f} Crore = {int(parl_cost/project_costs["Government Hospital (50 beds)"]):,} hospitals</div>',
                   unsafe_allow_html=True)

    st.markdown('<div class="insight-box">💡 This is not about criticising spending — it\'s about making trade-offs visible. Every ₹100 Cr of inefficiency = 200 rural health centers that were not built.</div>', unsafe_allow_html=True)
