import streamlit as st
import pandas as pd
import folium
from folium.plugins import HeatMap, MarkerCluster
from streamlit_folium import st_folium

# --- 1. Page Config & Styling ---
st.set_page_config(page_title="BharatHealth Gap Predictor", layout="wide")

st.title("🏥 BharatHealth: Specialist Access & Medical Desert Predictor")
st.markdown("""
    This dashboard identifies gaps in specialist healthcare across India. 
    **Red markers** indicate private facilities, while **Green markers** indicate affordable PM-JAY empanelled hospitals.
""")

# --- 2. Load the Master Data ---
@st.cache_data
def load_data():
    # Loading the file created in Step 2
    return pd.read_csv('master_healthcare_data.csv')

try:
    df = load_data()
except FileNotFoundError:
    st.error("❌ 'master_healthcare_data.csv' not found. Please run 'python process_data.py' first!")
    st.stop()

# --- 3. Sidebar Filters ---
st.sidebar.header("Filter Analytics")

# Specialty Filter
specialties = sorted(df['Specialty'].unique())
selected_specialty = st.sidebar.selectbox("Choose Specialty", specialties)

# Area Type Filter
areas = st.sidebar.multiselect("Area Category", ["Urban", "Rural"], default=["Urban", "Rural"])

# PM-JAY Toggle
pmjay_only = st.sidebar.toggle("Show only PM-JAY (Affordable) Care")

# Apply Filters to Dataframe
filtered_df = df[
    (df['Specialty'] == selected_specialty) & 
    (df['Area_Type'].isin(areas))
]

if pmjay_only:
    filtered_df = filtered_df[filtered_df['Is_PMJAY_Empanelled'] == True]

# --- 4. Key Metrics ---
m1, m2, m3 = st.columns(3)
m1.metric("Facilities Found", len(filtered_df))
m2.metric("Rural Reach", len(filtered_df[filtered_df['Area_Type'] == 'Rural']))
m3.metric("Avg Bed Capacity", int(filtered_df['Total_Beds'].mean()) if not filtered_df.empty else 0)

# --- 5. Geospatial Mapping ---
st.subheader(f"Map: {selected_specialty} Distribution")

if not filtered_df.empty:
    # Initialize Map centered on the average coordinates
    start_lat = filtered_df['Latitude'].mean()
    start_lon = filtered_df['Longitude'].mean()
    m = folium.Map(location=[start_lat, start_lon], zoom_start=7, tiles="CartoDB positron")

    # Add Heatmap Layer (Visualizes 'Density')
    heat_data = [[row['Latitude'], row['Longitude']] for _, row in filtered_df.iterrows()]
    HeatMap(heat_data, radius=15, blur=10, gradient={0.4: 'blue', 0.65: 'lime', 1: 'red'}).add_to(m)

    # Add Marker Cluster (Visualizes 'Individual Points')
    marker_cluster = MarkerCluster().add_to(m)
    for _, row in filtered_df.iterrows():
        # Color Logic: Green for PM-JAY, Red for others
        icon_color = 'green' if row['Is_PMJAY_Empanelled'] else 'red'
        
        folium.Marker(
            location=[row['Latitude'], row['Longitude']],
            popup=f"<b>{row['Facility_Name']}</b><br>Type: {row['Area_Type']}<br>PM-JAY: {row['Is_PMJAY_Empanelled']}",
            icon=folium.Icon(color=icon_color, icon='hospital-o', prefix='fa')
        ).add_to(marker_cluster)

    # Render Map
    st_folium(m, width=1200, height=550)
else:
    st.warning("No data found for the selected filters. Try adjusting the Area Category or PM-JAY toggle.")

# --- 6. The 'Desert' Insight Table ---
st.divider()
st.subheader("Data Insights: Area-wise Breakdown")
st.dataframe(filtered_df[['Facility_Name', 'Specialty', 'Area_Type', 'Is_PMJAY_Empanelled', 'Total_Beds']], use_container_width=True)