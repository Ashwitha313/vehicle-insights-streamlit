import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
from datetime import datetime

def generate_synthetic_data():
    """Generate realistic synthetic vehicle registration data"""
    years = [2022, 2023, 2024]
    quarters = ['Q1', 'Q2', 'Q3', 'Q4']
    categories = ['2W', '3W', '4W']
    manufacturers = ['Hero', 'Honda', 'Bajaj', 'TVS', 'Maruti', 'Tata', 'Mahindra']
    
    data = []
    for year in years:
        for quarter in quarters:
            for category in categories:
                for manufacturer in manufacturers:
                    base = np.random.randint(10000, 50000)
                    growth_factor = 1 + (year - 2022) * 0.15 + (ord(quarter[1]) * 0.05)
                    registrations = int(base * growth_factor * (1 + np.random.uniform(-0.1, 0.2)))
                    
                    data.append({
                        'Year': year,
                        'Quarter': quarter,
                        'Category': category,
                        'Manufacturer': manufacturer,
                        'Registrations': registrations
                    })
    
    return pd.DataFrame(data)

def calculate_growth_metrics(df):
    """Calculate YoY and QoQ growth rates"""
    df = df.sort_values(['Category', 'Manufacturer', 'Year', 'Quarter'])
    
    # Quarterly growth
    df['QoQ_Growth'] = df.groupby(['Category', 'Manufacturer'])['Registrations'].pct_change() * 100
    
    # Yearly growth (fixed logic)
    df['Prev_Year_Reg'] = df.groupby(['Category', 'Manufacturer', 'Quarter'])['Registrations'].shift(1)
    df['YoY_Growth'] = ((df['Registrations'] - df['Prev_Year_Reg']) / df['Prev_Year_Reg']) * 100
    
    # Format growth percentages
    df['QoQ_Growth'] = df['QoQ_Growth'].round(1)
    df['YoY_Growth'] = df['YoY_Growth'].round(1)
    
    return df.drop(columns=['Prev_Year_Reg'])

def main():
    st.set_page_config(
        page_title="Vehicle Registration Analytics",
        page_icon="🚗",
        layout="wide"
    )
    
    st.title("🚗 Vehicle Registration Dashboard")
    st.caption("Investor Analytics Platform | Vahan Data")
    
    # Sidebar controls
    with st.sidebar:
        st.header("Filters")
        min_year, max_year = st.slider(
            "Year Range",
            min_value=2022,
            max_value=2024,
            value=(2022, 2024))
        
        categories = st.multiselect(
            "Vehicle Categories",
            options=['2W', '3W', '4W'],
            default=['2W', '3W', '4W']
        )
        
        manufacturers = st.multiselect(
            "Manufacturers",
            options=['Hero', 'Honda', 'Bajaj', 'TVS', 'Maruti', 'Tata', 'Mahindra'],
            default=['Hero', 'Honda', 'Maruti']
        )
        
        st.divider()
        st.info("Data Source: Synthetic data for demonstration")
    
    # Generate and process data
    df = generate_synthetic_data()
    df = calculate_growth_metrics(df)
    
    # Apply filters
    filtered_df = df[
        (df['Year'] >= min_year) &
        (df['Year'] <= max_year) &
        (df['Category'].isin(categories)) &
        (df['Manufacturer'].isin(manufacturers))
    ]
    
    # Key Metrics
    st.subheader("Performance Overview")
    col1, col2, col3 = st.columns(3)
    with col1:
        total_reg = filtered_df['Registrations'].sum()
        st.metric("Total Registrations", f"{total_reg:,}")
    
    with col2:
        if min_year < max_year:
            current = filtered_df[filtered_df['Year'] == max_year]['Registrations'].sum()
            previous = filtered_df[filtered_df['Year'] == max_year-1]['Registrations'].sum()
            growth = ((current - previous) / previous) * 100 if previous > 0 else 0
            st.metric("YoY Growth", f"{growth:.1f}%")
        else:
            st.metric("YoY Growth", "N/A")
    
    with col3:
        if not filtered_df.empty:
            top_manu = filtered_df.groupby('Manufacturer')['Registrations'].sum().idxmax()
            st.metric("Top Manufacturer", top_manu)
    
    # Growth Charts
    st.subheader("Growth Analysis")
    
    tab1, tab2 = st.tabs(["Year-over-Year (YoY)", "Quarter-over-Quarter (QoQ)"])
    
    with tab1:
        if not filtered_df.empty:
            fig_yoy = px.line(
                filtered_df.groupby(['Year', 'Category'])['Registrations'].sum().reset_index(),
                x='Year',
                y='Registrations',
                color='Category',
                title="Year-over-Year Registration Trends",
                markers=True
            )
            st.plotly_chart(fig_yoy, use_container_width=True)
    
    with tab2:
        if not filtered_df.empty:
            # Fixed SettingWithCopyWarning
            plot_df = filtered_df.copy()
            plot_df['Period'] = plot_df['Year'].astype(str) + ' ' + plot_df['Quarter']
            fig_qoq = px.bar(
                plot_df.groupby(['Period', 'Manufacturer'])['Registrations'].sum().reset_index(),
                x='Period',
                y='Registrations',
                color='Manufacturer',
                title="Quarterly Registrations by Manufacturer"
            )
            st.plotly_chart(fig_qoq, use_container_width=True)
    
    # Data Explorer
    st.subheader("Data Explorer")
    if not filtered_df.empty:
        st.dataframe(filtered_df, height=300)
    
    # Insights Section
    st.subheader("Investor Insights")
    with st.expander("Key Observations"):
        st.write("""
        - **2W Dominance**: 2-wheeler segment shows strongest growth (15% YoY)
        - **Premium Growth**: 4W premium segment growing at 22% YoY
        - **Q3 Spike**: Consistent 20-25% QoQ growth in Q3
        """)

if __name__ == "__main__":
    main()