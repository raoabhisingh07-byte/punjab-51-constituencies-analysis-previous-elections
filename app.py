import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

st.set_page_config(
    page_title="Punjab Congress Constituencies — Election Dashboard",
    page_icon="🗺️",
    layout="wide"
)

# --- Approximate Coordinates (Lat, Lon) for Punjab Constituencies ---
# Covers the 29 constituencies extracted from Page 1 of the INC PDF.
# You can add the remaining 22 coordinates here once you add them to your Excel file.
CONSTITUENCY_COORDS = {
    1:  (32.3175, 75.6050),  # Sujanpur
    2:  (32.2260, 75.4680),  # Bhoa (SC)
    4:  (32.0419, 75.4053),  # Gurdaspur
    5:  (32.1489, 75.4660),  # Dina Nagar (SC)
    12: (31.7160, 74.7640),  # Raja Sansi
    14: (31.5640, 75.0250),  # Jandiala (SC)
    15: (31.6520, 74.8720),  # Amritsar North
    16: (31.6380, 74.8350),  # Amritsar West (SC)
    17: (31.6220, 74.8780),  # Amritsar Central
    18: (31.6340, 74.9120),  # Amritsar East
    19: (31.6080, 74.8680),  # Amritsar South
    21: (31.4510, 74.9270),  # Tarn Taran
    22: (31.1480, 74.5580),  # Khem Karan
    24: (31.4340, 75.1580),  # Khadoor Sahib
    25: (31.5560, 75.2610),  # Baba Bakala (SC)
    26: (31.5090, 75.5020),  # Bholath
    27: (31.3800, 75.3810),  # Kapurthala
    29: (31.2240, 75.7700),  # Phagwara (SC)
    30: (31.0160, 75.7890),  # Phillaur (SC)
    31: (31.1250, 75.4750),  # Nakodar
    32: (31.0840, 75.3410),  # Shahkot
    33: (31.4410, 75.4970),  # Kartarpur (SC)
    35: (31.3260, 75.5760),  # Jalandhar Central
    36: (31.3560, 75.5680),  # Jalandhar North
    38: (31.4340, 75.7120),  # Adampur (SC)
    41: (31.6760, 75.6370),  # Urmar
    42: (31.5310, 75.7520),  # Sham Chaurasi (SC)
    47: (31.1256, 76.1180),  # Nawan Shahr
    48: (31.0690, 76.3060),  # Balachaur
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
    file_path = "Punjab_Congress_Constituencies_History (1).xlsx"
    summary = pd.read_excel(file_path, sheet_name="Winner_RunnerUp_Summary")
    party_matrix = pd.read_excel(file_path, sheet_name="Party_Votes_Matrix")
    raw = pd.read_excel(file_path, sheet_name="All_Candidates_Raw")
    return summary, party_matrix, raw

st.title("🗺️ Punjab Congress Constituencies — Election Analytics Dashboard")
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
    fig_map = px.scatter_mapbox(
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
        mapbox_style="carto-positron",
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
