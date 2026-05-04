"""
Name: Jojo Raphino
CS230: Section 5
Data: Blue Bikes Boston Trips from Sept 2020
Description: This program provides an interactive dashboard to explore Blue Bikes usage patterns in Boston. 
It features time-of-day traffic analysis, geographic popularity by municipality, and trip duration trends.It handles "dirty data" by coercing invalid timestamps.
"""

import streamlit as st 
import pandas as pd
import matplotlib.pyplot as plt
import pydeck as pdk 
import numpy as np 

def load_data(path="blue_bike_sept_2020.csv"):
    df = pd.read_csv(path)
    # This helps the app from crashing if a date is formatted weirdly
    df['start_time'] = pd.to_datetime(df['starttime'], errors='coerce')
 
  # Drop rows where the time coversion failed
    df = df.dropna(subset=['start_time'])

# Extract features for analysis
    df['hour'] = df['start_time'].dt.hour
    df['day_of_week'] = df['start_time'].dt.day_name()

    df['start station latitude'] =  pd.to_numeric(df['start station latitude'])
    df['start station longitude'] =  pd.to_numeric(df['start station longitude'])
    return df

# For mapping purposes a municipality column is necessary
# Simplified for this example based on common Bostom zip codes

# 2. Filtering Functions
def filter_by_user(df, user_type):
    return df[df['usertype'] == user_type]

def filter_by_duration(df, min_dur):
    # Filter by trip duration (from seconds to minutes)
    return df[df['tripduration'] / 60 >= min_dur]

# 3. Visualization Functions
def create_hourly_chart(df, user_type):
    # Chart 1 - Matplotlib Bar Chart
    hourly_counts = df.groupby('hour').size()

    fig, ax = plt.subplots()
    ax.bar(hourly_counts.index, hourly_counts.values, color='forestgreen')
    ax.set_title(f"Peak Traffic Hours for {user_type}")
    ax.set_xlabel("Hour of Day (24h)")
    ax.set_ylabel("Number of Trips")
    return fig

def create_map(df):
    # Map - PyDeck Interactive Map
    map_data = df.groupby(['start station name', 'start station latitude', 'start station longitude']).size().reset_index(name='counts')

    view_state = pdk.ViewState(
        latitude=map_data['start station latitude'].mean(),
        longitude=map_data['start station longitude'].mean(),
        zoom=12,
        pitch=0
    )

    layer = pdk.Layer(
        "ScatterplotLayer",
        data =map_data,
        get_position='[start station longitude, start station latitude]',
        get_radius= 100,
        get_fill_color = [255, 165, 0, 160],
        pickable=True,
    )
    
    boston_map = pdk.Deck(
        layers=[layer],
        initial_view_state=view_state,
        tooltip={"text": "Station: {start station name}\nRides: {ride_count}"}
    )
    return boston_map

def create_day_chart(df, min_dur):
    # Chart 2 - Line Chart showing average duration by day
    # Pivot Table
    duration = df['tripduration'] / 60
    fig, ax = plt.subplots()
    # Plotting the histogram of individual ride minutes
    ax.hist(duration, bins=30, color='indianred', edgecolor='black', alpha=0.7, range =(min_dur,60))
    ax.set_title(f"Distribution of Ride Minutes (Min: {min_dur}m)")
    ax.set_xlabel("Minutes")
    ax.set_ylabel("Number of Rides")
    ax.set_xlim(min_dur,60)
    
    return fig

# 4 - Main Streamlit App
def main():
    st.title("Blue Bikes Boston: September 2020 Data Explorer")
    st.markdown("### Telling the story of bike usage in September 2020")
  
  # Sidebar Setup
    st.sidebar.header("Filter Options")

# Requirement - Streamlit Widgets
    u_type = st.sidebar.radio("Select User Type:", ["Subscriber", "Customer"])
    min_dur = st.sidebar.slider("Minimum Trip Duration (Minutes):", 0, 60, 15)

# Load and Clean
    df = load_data()
# Applying Filters
    filtered_df = filter_by_user(df, u_type)
    duration_df = filter_by_duration(filtered_df, min_dur)

# Layout: Two columns for metrics
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Trips Displayed", len(duration_df))
    with col2:
        st.metric("Avg Duration (Min)", round(duration_df['tripduration'].mean() / 60, 2))

    # Tab View for Clean UI
    tab1, tab2, tab3 = st.tabs(["Peak Hours", "Station Map", "Weekly Trends"])

    with tab1:
        st.header("When do people ride?")
        st.pyplot(create_hourly_chart(filtered_df, u_type))
        st.write("Notice how Subscribers usually follow commute hours (8AM & 5PM).")
    with tab2:
        st.header("Popular Starting Points")
        st.pydeck_chart(create_map(duration_df))
        st.caption("Larger circles indicate more frequent trip starts.")
    with tab3:
        st.header("Hourly Patterns")
        st.pyplot(create_day_chart(duration_df,min_dur))

if __name__ == "__main__":
    main()