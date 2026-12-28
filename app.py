import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Punjab Congress Constituencies — Election Dashboard",
    page_icon="🗺️",
    layout="wide"
)
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Playfair+Display:wght@600;700;800&display=swap');

/* Force Playfair Display on ALL Streamlit headings */
[data-testid="stHeading"] *,
[data-testid="stMarkdownContainer"] h1,
[data-testid="stMarkdownContainer"] h2,
[data-testid="stMarkdownContainer"] h3,
h1, h2, h3, h1 span, h2 span, h3 span {
    font-family: 'Playfair Display', Georgia, serif !important;
    font-weight: 700 !important;
    letter-spacing: -0.3px;
}

/* Keep Inter for body text, labels & metrics */
body, p, label, [data-testid="stMetricValue"], [data-testid="stMetricLabel"] {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif !important;
}
</style>
""", unsafe_allow_html=True)
# --- Approximate Coordinates (Lat, Lon) for Punjab Constituencies ---
# Covers the 29 constituencies extracted from Page 1 of the INC PDF.
# You can add the remaining 22 coordinates here once you add them to your Excel file.
CONSTITUENCY_COORDS = {
    1:   (32.3175, 75.6050),  # Sujanpur
    2:   (32.2260, 75.4680),  # Bhoa (SC)
    3:   (32.2643, 75.6421),  # Pathankot
    4:   (32.0419, 75.4053),  # Gurdaspur
    5:   (32.1489, 75.4660),  # Dina Nagar (SC)
    6:   (31.9580, 75.3880),  # Qadian
    7:   (31.8200, 75.2050),  # Batala
    8:   (31.7160, 75.3350),  # Sri Hargobindpur (SC)
    9:   (31.8600, 75.0400),  # Fatehgarh Churian
    10:  (32.0280, 75.0250),  # Dera Baba Nanak
    11:  (31.8420, 74.7580),  # Ajnala
    12:  (31.7160, 74.7640),  # Raja Sansi
    13:  (31.7580, 74.9560),  # Majitha
    14:  (31.5640, 75.0250),  # Jandiala (SC)
    15:  (31.6520, 74.8720),  # Amritsar North
    16:  (31.6380, 74.8350),  # Amritsar West (SC)
    17:  (31.6220, 74.8780),  # Amritsar Central
    18:  (31.6340, 74.9120),  # Amritsar East
    19:  (31.6080, 74.8680),  # Amritsar South
    20:  (31.6250, 74.7000),  # Attari (SC)
    21:  (31.4510, 74.9270),  # Tarn Taran
    22:  (31.1480, 74.5580),  # Khem Karan
    23:  (31.2810, 74.8620),  # Patti
    24:  (31.4340, 75.1580),  # Khadoor Sahib
    25:  (31.5560, 75.2610),  # Baba Bakala (SC)
    26:  (31.5090, 75.5020),  # Bholath
    27:  (31.3800, 75.3810),  # Kapurthala
    28:  (31.2130, 75.1950),  # Sultanpur Lodhi
    29:  (31.2240, 75.7700),  # Phagwara (SC)
    30:  (31.0160, 75.7890),  # Phillaur (SC)
    31:  (31.1250, 75.4750),  # Nakodar
    32:  (31.0840, 75.3410),  # Shahkot
    33:  (31.4410, 75.4970),  # Kartarpur (SC)
    34:  (31.3260, 75.5350),  # Jalandhar West (SC)
    35:  (31.3260, 75.5760),  # Jalandhar Central
    36:  (31.3560, 75.5680),  # Jalandhar North
    37:  (31.2820, 75.6120),  # Jalandhar Cantt
    38:  (31.4340, 75.7120),  # Adampur (SC)
    39:  (31.9460, 75.6150),  # Mukerian
    40:  (31.8160, 75.6560),  # Dasuya
    41:  (31.6760, 75.6370),  # Urmar
    42:  (31.5310, 75.7520),  # Sham Chaurasi (SC)
    43:  (31.5143, 75.9115),  # Hoshiarpur
    44:  (31.4160, 75.9250),  # Chabbewal (SC)
    45:  (31.2130, 76.1430),  # Garhshankar
    46:  (31.1900, 75.9950),  # Banga (SC)
    47:  (31.1256, 76.1180),  # Nawan Shahr
    48:  (31.0690, 76.3060),  # Balachaur
    49:  (31.2350, 76.4980),  # Anandpur Sahib
    50:  (30.9661, 76.5231),  # Rupnagar
    51:  (30.8930, 76.4020),  # Chamkaur Sahib (SC)
    52:  (30.7420, 76.6480),  # Kharar
    53:  (30.7046, 76.7179),  # S.A.S. Nagar (Mohali)
    54:  (30.6920, 76.3980),  # Bassi Pathana (SC)
    55:  (30.6435, 76.3970),  # Fatehgarh Sahib
    56:  (30.6108, 76.2300),  # Amloh
    57:  (30.7071, 76.2167),  # Khanna
    58:  (30.8380, 76.1850),  # Samrala
    59:  (30.8750, 76.0200),  # Sahnewal
    60:  (30.9180, 75.8850),  # Ludhiana East
    61:  (30.8750, 75.8600),  # Ludhiana South
    62:  (30.8650, 75.8250),  # Atam Nagar
    63:  (30.9010, 75.8573),  # Ludhiana Central
    64:  (30.8960, 75.8050),  # Ludhiana West
    65:  (30.9280, 75.8380),  # Ludhiana North
    66:  (30.8180, 75.8450),  # Gill (SC)
    67:  (30.7150, 76.0600),  # Payal (SC)
    68:  (30.8730, 75.6760),  # Dakha
    69:  (30.6510, 75.6030),  # Raikot (SC)
    70:  (30.7850, 75.4750),  # Jagraon (SC)
    71:  (30.5850, 75.2750),  # Nihal Singh Wala (SC)
    72:  (30.6920, 75.0020),  # Baghapurana
    73:  (30.8165, 75.1717),  # Moga
    74:  (30.9450, 75.2280),  # Dharamkot
    75:  (30.9718, 74.9896),  # Zira
    76:  (30.9231, 74.6140),  # Firozpur City
    77:  (30.8400, 74.5500),  # Firozpur Rural (SC)
    78:  (30.7280, 74.4020),  # Guru Har Sahai
    79:  (30.6060, 74.2620),  # Jalalabad
    80:  (30.4036, 74.0250),  # Fazilka
    81:  (30.1453, 74.1993),  # Abohar
    82:  (30.0880, 74.3650),  # Balluana (SC)
    83:  (30.1930, 74.3750),  # Lambi
    84:  (30.2010, 74.6680),  # Gidderbaha
    85:  (30.2120, 74.4860),  # Malout (SC)
    86:  (30.4762, 74.5122),  # Muktsar
    87:  (30.6750, 74.7560),  # Faridkot
    88:  (30.5820, 74.8220),  # Kotkapura
    89:  (30.4150, 74.8120),  # Jaitu (SC)
    90:  (30.2640, 75.2340),  # Rampura Phul
    91:  (30.2780, 74.9960),  # Bhucho Mandi (SC)
    92:  (30.2110, 74.9455),  # Bathinda Urban
    93:  (30.1450, 74.9120),  # Bathinda Rural (SC)
    94:  (29.9855, 75.0865),  # Talwandi Sabo
    95:  (30.0820, 75.2420),  # Maur
    96:  (29.9880, 75.3930),  # Mansa
    97:  (29.6920, 75.2390),  # Sardulgarh
    98:  (29.9270, 75.5660),  # Budhlada (SC)
    99:  (29.9460, 75.8050),  # Lehra
    100: (30.0710, 75.9890),  # Dirba (SC)
    101: (30.1280, 75.8030),  # Sunam
    102: (30.3200, 75.3880),  # Bhadaur (SC)
    103: (30.3745, 75.5487),  # Barnala
    104: (30.4530, 75.5730),  # Mehal Kalan (SC)
    105: (30.5250, 75.8790),  # Malerkotla
    106: (30.5300, 75.9620),  # Amargarh
    107: (30.3710, 75.8620),  # Dhuri
    108: (30.2458, 75.8421),  # Sangrur
    109: (30.3750, 76.1530),  # Nabha (SC)
    110: (30.3350, 76.3820),  # Patiala Rural
    111: (30.4780, 76.5920),  # Rajpura
    112: (30.5880, 76.8450),  # Dera Bassi
    113: (30.3330, 76.6250),  # Ghanaur
    114: (30.2950, 76.5120),  # Sanour
    115: (30.3398, 76.3869),  # Patiala
    116: (30.1480, 76.1920),  # Samana
    117: (29.9460, 76.0460),  # Shutrana (SC)
}
PARTY_COLORS = {
    "INC": "#19AAED",
    "AAP": "#009999",
    "SAD": "#1D3557",
    "BJP": "#FF9933",
    "BSP": "#22409A",
    "IND": "#8D99AE",
}

@st.cache_data
def load_data():
    file_path = "Punjab_Congress_Constituencies_History (2).xlsx"
    summary = pd.read_excel(file_path, sheet_name="Winner_RunnerUp_Summary")
    party_matrix = pd.read_excel(file_path, sheet_name="Party_Votes_Matrix")
    raw = pd.read_excel(file_path, sheet_name="All_Candidates_Raw")
    return summary, party_matrix, raw

col_logo, col_heading = st.columns([0.07, 0.93], vertical_alignment="center")
with col_logo:
    st.image("punjab_icon.png", width=48)
with col_heading:
    st.markdown(
        "<h1 style=\"margin:0; padding:0; font-family:'Playfair Display', Georgia, serif; "
        "font-weight:700; font-size:2.2rem; line-height:1.15;\">"
        "Punjab Congress Constituencies — Election Analytics Dashboard</h1>",
        unsafe_allow_html=True,
    )
st.caption("Front-page voter overview, interactive constituency map, and deep-dive margin/buffer candidate analysis.")

try:
    summary, party_matrix, raw = load_data()
except FileNotFoundError:
    st.error("Missing `Punjab_Congress_Constituencies_History.xlsx`. Upload it to your GitHub repo in the same folder as `app.py`.")
    st.stop()

# --- Global Year Selector ---
all_years = sorted(summary["Year"].dropna().unique(), reverse=True)
col_title, col_yr = st.columns([3, 1])
with col_yr:
    selected_year = st.selectbox("📅 Select Election Year", all_years, index=0)

year_sum = summary[summary["Year"] == selected_year].copy()
year_raw = raw[raw["Year"] == selected_year].copy()

# ==============================================================================
# SECTION 1: FRONT PAGE — ALL VOTERS & PARTY-WISE VOTES IN PREVIOUS ELECTIONS
# ==============================================================================
st.header(f"1. Front-Page Overview — Voters & Party Votes ({selected_year})")

total_valid_votes = year_sum["Valid_Votes"].sum()
total_electors = year_raw.drop_duplicates(subset=["Constituency_No"])["Electors"].sum() if "Electors" in year_raw.columns else 0
avg_turnout = year_sum["Turnout_Percentage"].mean()
inc_wins = (year_sum["Winner_Party"] == "INC").sum()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Constituencies", f"{year_sum['Constituency_No'].nunique()}")
k2.metric("Total Electors (Voters)", f"{int(total_electors):,}" if total_electors > 0 else "N/A")
k3.metric("Total Valid Votes Polled", f"{int(total_valid_votes):,}")
k4.metric("Avg Voter Turnout", f"{avg_turnout:.1f}%" if pd.notna(avg_turnout) else "N/A")
k5.metric(f"INC Wins ({selected_year})", f"{inc_wins} / {len(year_sum)}")

# Party-wise total votes bar chart + seats pie chart
c_left, c_right = st.columns([3, 2])

with c_left:
    party_totals = (
        year_raw.groupby("Party", as_index=False)["Votes"]
        .sum()
        .sort_values("Votes", ascending=False)
        .head(8)
    )
    party_totals["Vote_%"] = (party_totals["Votes"] / total_valid_votes * 100).round(2) if total_valid_votes > 0 else 0
    fig_party = px.bar(
        party_totals,
        x="Party",
        y="Votes",
        color="Party",
        color_discrete_map=PARTY_COLORS,
        text=party_totals["Vote_%"].apply(lambda x: f"{x}%"),
        title=f"Total Votes Won by Each Party ({selected_year})"
    )
    fig_party.update_traces(textposition="outside")
    fig_party.update_layout(showlegend=False, yaxis_title="Total Votes")
    st.plotly_chart(fig_party, use_container_width=True)

with c_right:
    seat_counts = year_sum["Winner_Party"].value_counts().reset_index()
    seat_counts.columns = ["Party", "Seats"]
    fig_seats = px.pie(
        seat_counts,
        names="Party",
        values="Seats",
        color="Party",
        color_discrete_map=PARTY_COLORS,
        hole=0.4,
        title=f"Seat Share ({selected_year})"
    )
    st.plotly_chart(fig_seats, use_container_width=True)

st.divider()

# ==============================================================================
# SECTION 2: INTERACTIVE MAP OF PUNJAB (TAP / HOVER FOR POP-UP DATA)
# ==============================================================================
st.header(f"2. Interactive Map of Punjab — {selected_year} Results")
st.info("Hover over or tap any highlighted constituency dot on the map to pop up its winner, runner-up, margin, and vote shares.")

map_df = year_sum.copy()
map_df["lat"] = map_df["Constituency_No"].map(lambda x: CONSTITUENCY_COORDS.get(int(x), (None, None))[0])
map_df["lon"] = map_df["Constituency_No"].map(lambda x: CONSTITUENCY_COORDS.get(int(x), (None, None))[1])
map_df = map_df.dropna(subset=["lat", "lon"]).copy()

if not map_df.empty:
    fig_map = px.scatter_map(
        map_df,
        lat="lat",
        lon="lon",
        color="Winner_Party",
        color_discrete_map=PARTY_COLORS,
        size="Valid_Votes",
        size_max=22,
        hover_name="Constituency_Name",
        hover_data={
            "lat": False,
            "lon": False,
            "Constituency_No": True,
            "Winner_Candidate": True,
            "Winner_Party": True,
            "Winner_Votes": ":,",
            "Winner_Vote_Share_%": True,
            "RunnerUp_Candidate": True,
            "RunnerUp_Party": True,
            "RunnerUp_Votes": ":,",
            "Margin": ":,",
            "Margin_Percentage": True,
            "Turnout_Percentage": True,
        },
        zoom=7,
        center={"lat": 31.38, "lon": 75.50},
        map_style="carto-positron",
        height=550,
    )
    fig_map.update_layout(margin={"r": 0, "t": 10, "l": 0, "b": 0})
    st.plotly_chart(fig_map, use_container_width=True)
else:
    st.warning("No coordinates matched the constituency numbers in your dataset.")

st.divider()

# ==============================================================================
# SECTION 3: CONSTITUENCY DROPDOWN — WINNER, RUNNER-UP, BUFFER & CASCADING DATA
# ==============================================================================
st.header("3. Constituency Deep-Dive & Buffer Candidate Analysis")

const_list = (
    year_sum[["Constituency_No", "Constituency_Name"]]
    .drop_duplicates()
    .sort_values("Constituency_No")
)
const_options = [f"{int(r.Constituency_No)} — {r.Constituency_Name}" for r in const_list.itertuples()]
selected_label = st.selectbox("🔽 Select a Constituency", const_options)
selected_no = int(selected_label.split(" — ")[0])
selected_name = selected_label.split(" — ")[1]

# Filter single constituency data
c_summary = year_sum[year_sum["Constituency_No"] == selected_no].iloc[0]
c_all_cands = year_raw[year_raw["Constituency_No"] == selected_no].sort_values("Position").copy()
margin_votes = int(c_summary["Margin"])

# --- Winner vs Runner-Up Summary Cards ---
st.subheader(f"📍 {selected_name} (#{selected_no}) — {selected_year} Contest")

w_col, r_col, m_col = st.columns(3)
with w_col:
    st.success(
        f"**🏆 WINNER**\n\n"
        f"**{c_summary['Winner_Candidate']}** ({c_summary['Winner_Party']})\n\n"
        f"Votes: **{int(c_summary['Winner_Votes']):,}** ({c_summary['Winner_Vote_Share_%']}%)"
    )
with r_col:
    st.warning(
        f"**🥈 RUNNER-UP**\n\n"
        f"**{c_summary['RunnerUp_Candidate']}** ({c_summary['RunnerUp_Party']})\n\n"
        f"Votes: **{int(c_summary['RunnerUp_Votes']):,}** ({c_summary['RunnerUp_Vote_Share_%']}%)"
    )
with m_col:
    st.error(
        f"**⚔️ MARGIN / LOST BY**\n\n"
        f"**{margin_votes:,} votes** ({c_summary['Margin_Percentage']}%)\n\n"
        f"Turnout: **{c_summary['Turnout_Percentage']}%** | Valid Votes: **{int(c_summary['Valid_Votes']):,}**"
    )

# --- Buffer / Spoiler Candidate Analysis ---
st.subheader("🔄 Buffer / Potential Swing Candidates (Below Runner-Up)")

others = c_all_cands[c_all_cands["Position"] >= 3].copy()
if not others.empty:
    others["Ratio_to_Margin"] = (others["Votes"] / margin_votes).round(2) if margin_votes > 0 else 0
    others["Buffer_Impact"] = others["Votes"].apply(
        lambda v: "🚨 GREATER than Margin (Could Flip Result)" if v >= margin_votes else "Below Margin"
    )
    high_impact = others[others["Votes"] >= margin_votes]
    if not high_impact.empty:
        st.markdown(
            f"**{len(high_impact)} buffer candidate(s)** polled more votes than the winning margin of **{margin_votes:,} votes**. "
            f"Vote consolidation from any of these could have flipped the seat."
        )
    else:
        st.markdown(
            f"No single 3rd+ candidate polled more than the winning margin (**{margin_votes:,} votes**). "
            f"A coalition/combined swing would be needed."
        )

    display_cols = [c for c in ["Position", "Candidate", "Party", "Votes", "Vote_Share_Percentage", "Ratio_to_Margin", "Buffer_Impact", "Incumbent", "Turncoat", "No_Terms"] if c in others.columns]
    st.dataframe(others[display_cols], use_container_width=True, hide_index=True)
else:
    st.write("No additional candidate data available for this election year.")

# --- Cascading Historical Aspects ---
st.subheader(f"📈 Cascading Historical Trend — {selected_name} (All Elections)")

hist_raw = raw[raw["Constituency_No"] == selected_no].copy()
top_parties = hist_raw.groupby("Party")["Votes"].sum().nlargest(5).index
hist_plot = hist_raw[hist_raw["Party"].isin(top_parties)].sort_values("Year")

col_h1, col_h2 = st.columns([3, 2])
with col_h1:
    fig_hist = px.line(
        hist_plot,
        x="Year",
        y="Vote_Share_Percentage",
        color="Party",
        color_discrete_map=PARTY_COLORS,
        markers=True,
        title=f"Party Vote Share % Across Elections — {selected_name}"
    )
    st.plotly_chart(fig_hist, use_container_width=True)

with col_h2:
    hist_sum = summary[summary["Constituency_No"] == selected_no].sort_values("Year", ascending=False)
    st.markdown("**Past Winners & Margins**")
    st.dataframe(
        hist_sum[["Year", "Winner_Party", "Winner_Candidate", "RunnerUp_Party", "Margin", "Margin_Percentage"]],
        use_container_width=True,
        hide_index=True
    )
import plotly.graph_objects as go

st.markdown(f"### 🗺️ Detailed Village & Town Map — {selected_ac_name} (#{selected_ac_no})")
st.caption("Zoom in or pan around to view all villages, towns, and road networks in this constituency.")

if selected_ac_no in CONSTITUENCY_COORDS:
    lat, lon = CONSTITUENCY_COORDS[selected_ac_no]

    detail_fig = go.Figure(go.Scattermapbox(
        lat=[lat],
        lon=[lon],
        mode="markers+text",
        marker=go.scattermapbox.Marker(size=14, color="#E63946"),
        text=[f"{selected_ac_name} (#{selected_ac_no})"],
        textposition="top center",
        hoverinfo="text"
    ))

    detail_fig.update_layout(
        mapbox=dict(
            style="open-street-map",
            center=dict(lat=lat, lon=lon),
            zoom=10.8,  # Shows surrounding villages & towns automatically
        ),
        margin=dict(l=0, r=0, t=0, b=0),
        height=480,
    )

    st.plotly_chart(detail_fig, use_container_width=True)
else:
    st.info("Coordinates for this constituency are not available yet.")
