import streamlit as st
import fastf1
import fastf1.plotting
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
import warnings
warnings.filterwarnings('ignore')

# Setup
fastf1.Cache.enable_cache('cache')

# Page config
st.set_page_config(
    page_title="F1 Driver Performance Analyzer",
    page_icon="🏎️",
    layout="wide"
)

# Custom CSS
st.markdown("""
    <style>
    .main { background-color: #0e1117; }
    .stApp { background-color: #0e1117; }
    h1 { color: #FF1E00; }
    h2 { color: #ffffff; }
    </style>
""", unsafe_allow_html=True)

# Title
st.title("🏎️ F1 Driver Performance Analyzer")
st.markdown("### Analyze real F1 telemetry and performance data!")

# Sidebar
st.sidebar.header("🏁 Race Selection")
year = st.sidebar.selectbox("Season", [2023, 2022, 2021])
race_options = [
    'Bahrain', 'Saudi Arabia', 'Australia', 'Azerbaijan',
    'Miami', 'Monaco', 'Spain', 'Canada', 'Britain',
    'Hungary', 'Belgium', 'Netherlands', 'Italy',
    'Singapore', 'Japan', 'Qatar', 'USA', 'Mexico',
    'Brazil', 'Las Vegas', 'Abu Dhabi'
]
race = st.sidebar.selectbox("Race", race_options)
session_type = st.sidebar.selectbox("Session", ['R', 'Q'],
    format_func=lambda x: 'Race' if x == 'R' else 'Qualifying')

# Load session
@st.cache_data
def load_session(year, race, session_type):
    session = fastf1.get_session(year, race, session_type)
    session.load()
    return session

with st.spinner(f"Loading {race} {year} data..."):
    try:
        session = load_session(year, race, session_type)
        st.success(f"✅ Loaded {session.event['EventName']} {year}!")
    except Exception as e:
        st.error(f"Could not load this race: {e}")
        st.stop()

# Drivers
drivers = sorted(session.laps['Driver'].unique().tolist())
st.sidebar.header("🧑‍✈️ Driver Selection")
driver1 = st.sidebar.selectbox("Driver 1", drivers, index=0)
driver2 = st.sidebar.selectbox("Driver 2", drivers, index=1)

# ---- RACE RESULTS ----
st.header("🏁 Race Results")
try:
    results = session.results[['DriverNumber', 'FullName', 'TeamName', 'Position', 'Points']].copy()
    results['Position'] = results['Position'].astype(str).replace('nan', 'DNF')
    results = results.sort_values('Position')
    st.dataframe(results, use_container_width=True, hide_index=True)
except:
    st.warning("Results not available for this session")

# ---- LAP TIME COMPARISON ----
st.header(f"📊 Lap Time Comparison: {driver1} vs {driver2}")
try:
    laps_d1 = session.laps.pick_drivers(driver1).pick_quicklaps().reset_index()
    laps_d2 = session.laps.pick_drivers(driver2).pick_quicklaps().reset_index()

    fig1 = go.Figure()
    fig1.add_trace(go.Scatter(
        x=laps_d1['LapNumber'],
        y=laps_d1['LapTime'].dt.total_seconds(),
        mode='lines+markers',
        name=driver1,
        line=dict(color='#FF1E00', width=2)
    ))
    fig1.add_trace(go.Scatter(
        x=laps_d2['LapNumber'],
        y=laps_d2['LapTime'].dt.total_seconds(),
        mode='lines+markers',
        name=driver2,
        line=dict(color='#00D2FF', width=2)
    ))
    fig1.update_layout(
        template='plotly_dark',
        xaxis_title='Lap Number',
        yaxis_title='Lap Time (seconds)',
        hovermode='x unified',
        height=400
    )
    st.plotly_chart(fig1, use_container_width=True)
except Exception as e:
    st.warning(f"Lap time data not available: {e}")

# ---- SPEED TRACE ----
st.header(f"⚡ Speed Trace — Fastest Lap")
try:
    fast_d1 = session.laps.pick_drivers(driver1).pick_fastest()
    fast_d2 = session.laps.pick_drivers(driver2).pick_fastest()
    tel_d1 = fast_d1.get_telemetry().add_distance()
    tel_d2 = fast_d2.get_telemetry().add_distance()

    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(
        x=tel_d1['Distance'], y=tel_d1['Speed'],
        mode='lines', name=driver1,
        line=dict(color='#FF1E00', width=2)
    ))
    fig2.add_trace(go.Scatter(
        x=tel_d2['Distance'], y=tel_d2['Speed'],
        mode='lines', name=driver2,
        line=dict(color='#00D2FF', width=2)
    ))
    fig2.update_layout(
        template='plotly_dark',
        xaxis_title='Distance (meters)',
        yaxis_title='Speed (km/h)',
        hovermode='x unified', height=400
    )
    st.plotly_chart(fig2, use_container_width=True)
except Exception as e:
    st.warning(f"Speed trace not available: {e}")

# ---- THROTTLE AND BRAKE TRACE ----
st.header(f"🦶 Throttle & Brake Trace — {driver1} vs {driver2}")
try:
    col1, col2 = st.columns(2)

    with col1:
        st.subheader(f"🔴 {driver1}")
        fig_t1 = go.Figure()
        fig_t1.add_trace(go.Scatter(
            x=tel_d1['Distance'], y=tel_d1['Throttle'],
            mode='lines', name='Throttle',
            line=dict(color='#00FF00', width=2)
        ))
        fig_t1.add_trace(go.Scatter(
            x=tel_d1['Distance'], y=tel_d1['Brake'].astype(int) * 100,
            mode='lines', name='Brake',
            line=dict(color='#FF0000', width=2)
        ))
        fig_t1.update_layout(
            template='plotly_dark',
            xaxis_title='Distance (m)',
            yaxis_title='% Applied',
            height=300
        )
        st.plotly_chart(fig_t1, use_container_width=True)

    with col2:
        st.subheader(f"🔵 {driver2}")
        fig_t2 = go.Figure()
        fig_t2.add_trace(go.Scatter(
            x=tel_d2['Distance'], y=tel_d2['Throttle'],
            mode='lines', name='Throttle',
            line=dict(color='#00FF00', width=2)
        ))
        fig_t2.add_trace(go.Scatter(
            x=tel_d2['Distance'], y=tel_d2['Brake'].astype(int) * 100,
            mode='lines', name='Brake',
            line=dict(color='#FF0000', width=2)
        ))
        fig_t2.update_layout(
            template='plotly_dark',
            xaxis_title='Distance (m)',
            yaxis_title='% Applied',
            height=300
        )
        st.plotly_chart(fig_t2, use_container_width=True)
except Exception as e:
    st.warning(f"Throttle/brake data not available: {e}")

# ---- SECTOR TIMES ----
st.header(f"⏱️ Sector Time Comparison")
try:
    def get_avg_sectors(driver):
        laps = session.laps.pick_drivers(driver).pick_quicklaps()
        s1 = laps['Sector1Time'].dt.total_seconds().mean()
        s2 = laps['Sector2Time'].dt.total_seconds().mean()
        s3 = laps['Sector3Time'].dt.total_seconds().mean()
        return [s1, s2, s3]

    s_d1 = get_avg_sectors(driver1)
    s_d2 = get_avg_sectors(driver2)

    fig_s = go.Figure()
    fig_s.add_trace(go.Bar(
        name=driver1,
        x=['Sector 1', 'Sector 2', 'Sector 3'],
        y=s_d1,
        marker_color='#FF1E00'
    ))
    fig_s.add_trace(go.Bar(
        name=driver2,
        x=['Sector 1', 'Sector 2', 'Sector 3'],
        y=s_d2,
        marker_color='#00D2FF'
    ))
    fig_s.update_layout(
        template='plotly_dark',
        barmode='group',
        yaxis_title='Average Time (seconds)',
        height=400
    )
    st.plotly_chart(fig_s, use_container_width=True)
except Exception as e:
    st.warning(f"Sector data not available: {e}")

# ---- TYRE STRATEGY ----
st.header("🔄 Tyre Strategy")
try:
    laps = session.laps.copy()
    laps = laps[laps['Driver'].isin([driver1, driver2])]
    compound_colors = {
        'SOFT': '#FF3333', 'MEDIUM': '#FFD700',
        'HARD': '#FFFFFF', 'INTERMEDIATE': '#39B54A', 'WET': '#0067FF'
    }
    fig3 = go.Figure()
    for driver in [driver1, driver2]:
        driver_laps = laps[laps['Driver'] == driver]
        for compound in driver_laps['Compound'].unique():
            compound_laps = driver_laps[driver_laps['Compound'] == compound]
            fig3.add_trace(go.Scatter(
                x=compound_laps['LapNumber'],
                y=[driver] * len(compound_laps),
                mode='markers',
                name=f"{driver} - {compound}",
                marker=dict(
                    color=compound_colors.get(compound, '#FFFFFF'),
                    size=12, symbol='square'
                )
            ))
    fig3.update_layout(
        template='plotly_dark',
        xaxis_title='Lap Number',
        yaxis_title='Driver',
        height=300
    )
    st.plotly_chart(fig3, use_container_width=True)
except Exception as e:
    st.warning(f"Tyre data not available: {e}")

# ---- WEATHER ----
st.header("🌦️ Weather During Race")
try:
    weather = session.weather_data
    fig_w = go.Figure()
    fig_w.add_trace(go.Scatter(
        x=weather['Time'].dt.total_seconds() / 60,
        y=weather['AirTemp'],
        mode='lines', name='Air Temp (°C)',
        line=dict(color='#FF6B6B', width=2)
    ))
    fig_w.add_trace(go.Scatter(
        x=weather['Time'].dt.total_seconds() / 60,
        y=weather['TrackTemp'],
        mode='lines', name='Track Temp (°C)',
        line=dict(color='#FFD700', width=2)
    ))
    fig_w.update_layout(
        template='plotly_dark',
        xaxis_title='Race Time (minutes)',
        yaxis_title='Temperature (°C)',
        hovermode='x unified',
        height=350
    )
    st.plotly_chart(fig_w, use_container_width=True)

    avg_humidity = weather['Humidity'].mean()
    rainfall = weather['Rainfall'].any()
    col1, col2 = st.columns(2)
    col1.metric("💧 Avg Humidity", f"{avg_humidity:.1f}%")
    col2.metric("🌧️ Rainfall", "Yes" if rainfall else "No")
except Exception as e:
    st.warning(f"Weather data not available: {e}")

st.markdown("---")
st.markdown("🏎️ Built with FastF1 + Streamlit | Real F1 Telemetry Data")