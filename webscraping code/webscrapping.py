import streamlit as st
import plotly.express as px
import pandas as pd
import os
import warnings
import numpy as np
warnings.filterwarnings("ignore")

# Page configuration with mobile-friendly settings
st.set_page_config(
    page_title="Web Scraping Analysis",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for mobile responsiveness
st.markdown("""
    <style>
    /* Main container adjustments */
    .main .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
    }
    
    /* Sidebar styling */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #2c3e50 0%, #1a1a2e 100%);
    }
    
    [data-testid="stSidebar"] .sidebar-content {
        padding-top: 1rem;
    }
    
    [data-testid="stSidebar"] h1, 
    [data-testid="stSidebar"] h2, 
    [data-testid="stSidebar"] h3 {
        color: #ffffff !important;
    }
    
    [data-testid="stSidebar"] label {
        color: #ffffff !important;
        font-weight: 500;
    }
    
    [data-testid="stSidebar"] .stMultiSelect div div div div {
        background-color: #34495e !important;
        color: white !important;
    }
    
    [data-testid="stSidebar"] .stSlider div div {
        color: white;
    }
    
    /* Mobile responsive adjustments */
    @media (max-width: 768px) {
        .main .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
        }
        
        [data-testid="stSidebar"] {
            min-width: 200px !important;
            max-width: 250px !important;
        }
        
        .stMetric {
            min-width: 100% !important;
        }
        
        .element-container {
            margin-bottom: 1rem !important;
        }
    }
    
    /* Card-like containers for metrics */
    .metric-card {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        border-radius: 10px;
        padding: 1rem;
        color: white;
        margin-bottom: 1rem;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    .metric-card h3 {
        margin: 0;
        font-size: 0.9rem;
        opacity: 0.9;
    }
    
    .metric-card .value {
        font-size: 1.5rem;
        font-weight: bold;
        margin: 0.5rem 0;
    }
    
    /* Filter section styling */
    .filter-section {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 10px;
        padding: 1rem;
        margin-bottom: 1.5rem;
        border-left: 4px solid #667eea;
        color: white !important;
        font-weight: bold;
    }
    
    /* Button styling */
    .stButton button {
        width: 100%;
        background: linear-gradient(45deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        padding: 0.75rem 1.5rem;
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton button:hover {
        transform: translateY(-2px);
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.2);
    }
    
    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #667eea;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #555;
    }
    </style>
""", unsafe_allow_html=True)

# Title with gradient effect
st.markdown("""
    <div style='background: linear-gradient(45deg, #667eea 0%, #764ba2 100%); 
                padding: 2rem; 
                border-radius: 15px; 
                margin-bottom: 2rem;
                text-align: center;
                color: white;'>
        <h1 style='margin: 0; font-size: 2.5rem;'>📱 Smartphone Market Analysis Dashboard</h1>
        <p style='margin: 0.5rem 0 0 0; opacity: 0.9;'>Real-time Mobile Phone Market Insights</p>
    </div>
""", unsafe_allow_html=True)

# Load data function (same as before)
@st.cache_data
def load_data():
    try:
        df = pd.read_csv('df_products (3).csv')
        # Data cleaning and preprocessing
        df['price'] = pd.to_numeric(df["price"], errors='coerce')
        df['old_price'] = pd.to_numeric(df['old_price'], errors='coerce')
        df['storage'] = pd.to_numeric(df['storage'], errors='coerce')
        df['ram'] = pd.to_numeric(df['ram'], errors='coerce')
        df['battery'] = pd.to_numeric(df['battery'], errors='coerce')
        df['rear_camera'] = pd.to_numeric(df['rear_camera'], errors='coerce')
        df['front_camera'] = pd.to_numeric(df['front_camera'], errors='coerce')
        df['screen_size'] = pd.to_numeric(df['screen_size'], errors='coerce')
        
        # Calculate discount percentage
        df['discount_percent'] = np.where(
            df['old_price'] > 0,
            ((df['old_price'] - df['price']) / df['old_price']) * 100,
            0
        )
        
        # Categorize price ranges
        def categorize_price(price):
            if price < 5000:
                return 'Budget (< 5K)'
            elif price < 10000:
                return 'Mid-Range (5K-10K)'
            elif price < 20000:
                return 'Premium Mid-Range (10K-20K)'
            elif price < 40000:
                return 'High-End (20K-40K)'
            else:
                return 'Flagship (> 40K)'
        df['price_category'] = df['price'].apply(categorize_price)
        
        # Extract processor brand
        def extract_processor_brand(processor):
            processor_lower = str(processor).lower()
            if 'snapdragon' in processor_lower:
                return 'Snapdragon'
            elif 'mediatek' in processor_lower or 'mtk' in processor_lower:
                return 'Mediatek'
            elif 'exynos' in processor_lower:
                return 'Exynos'
            elif 'apple' in processor_lower or 'a' in processor_lower:
                return 'Apple'
            elif 'dimensity' in processor_lower:
                return 'Dimensity'
            elif 'helio' in processor_lower:
                return 'Helio'
            elif 'qualcomm' in processor_lower:
                return 'Qualcomm'
            elif 'unisoc' in processor_lower:
                return 'Unisoc'
            else:
                return 'Other'
        
        df['processor_brand'] = df['processor'].apply(extract_processor_brand)
        
        # Categorize battery size
        def categorize_battery(battery):
            if battery < 4000:
                return 'Small (<4000mAh)'
            elif battery < 5000:
                return 'Standard (4000-5000mAh)'
            elif battery < 6000:
                return 'Large (5000-6000mAh)'
            else:
                return 'Extra Large (>6000mAh)'
        
        df['battery_category'] = df['battery'].apply(categorize_battery)
        
        # Clean network column
        df['network'] = df['network'].where(
            df['network'].str.contains('4G|5G', case=False, na=False)
        )
        df['network'] = df['network'].str.replace(' LTE', '', regex=False)
        df['network'] = df['network'].fillna('4G')

        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

df = load_data()

# Sidebar with improved styling
with st.sidebar:
    # Sidebar header with icon
    st.markdown("""
        <div style='text-align: center; margin-bottom: 2rem;'>
            <h2 style='color: white; margin-bottom: 0.5rem;'>📊 Filters</h2>
            <div style='height: 3px; background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                        width: 80%; margin: 0 auto; border-radius: 2px;'></div>
        </div>
    """, unsafe_allow_html=True)
    
    # Filter sections with cards
    st.markdown('<div class="filter-section" style="color:#fffff"> 🌐 Select Site', unsafe_allow_html=True)
    # st.markdown("**🌐 Select Site**")
    sites = st.multiselect(
        "Choose websites:",
        options=sorted(df['site'].unique()),
        default=sorted(df['site'].unique()),
        label_visibility="collapsed"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="filter-section">', unsafe_allow_html=True)
    st.markdown("**🏷️ Select Brand**")
    brands = st.multiselect(
        "Choose brands:",
        options=sorted(df['brand'].unique()),
        default=sorted(df['brand'].unique()),
        label_visibility="collapsed"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="filter-section">', unsafe_allow_html=True)
    st.markdown("**💰 Price Range**")
    min_price = float(df['price'].min())
    max_price = float(df['price'].max())
    price_range = st.slider(
        "Select price range:",
        min_value=min_price,
        max_value=max_price,
        value=(min_price, max_price),
        step=1000.0,
        label_visibility="collapsed",
        format="₹%.0f"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="filter-section">', unsafe_allow_html=True)
    st.markdown("**📶 Network Type**")
    networks = st.multiselect(
        "Select network types:",
        options=sorted(df['network'].unique().tolist()),
        default=sorted(df['network'].unique().tolist()),
        label_visibility="collapsed"
    )
    st.markdown('</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="filter-section">', unsafe_allow_html=True)
        st.markdown("**💾 Storage**")
        storage_options = sorted(df['storage'].dropna().unique())
        storage_options_str = [f"{int(r)} GB" for r in storage_options]
        storage = st.multiselect(
            "Select storage:",
            options=storage_options_str,
            default=storage_options_str,
            label_visibility="collapsed"
        )
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="filter-section">', unsafe_allow_html=True)
        st.markdown("**⚡ RAM**")
        ram_options = sorted(df['ram'].dropna().unique())
        ram_options_str = [f"{int(r)} GB" for r in ram_options]
        ram = st.multiselect(
            "Select RAM:",
            options=ram_options_str,
            default=ram_options_str,
            label_visibility="collapsed"
        )
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown('<div class="filter-section">', unsafe_allow_html=True)
    show_discounts = st.checkbox("🎯 Show Only Discounted Items", False)
    st.markdown('</div>', unsafe_allow_html=True)
    
    # Reset filters button
    if st.button("🔄 Reset All Filters", use_container_width=True):
        st.rerun()
    
    # Sidebar metrics
    st.markdown("---")
    st.markdown('<div style="color: white; text-align: center;">', unsafe_allow_html=True)
    st.markdown("### 📊 Quick Stats")
    st.markdown('</div>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    with col1:
        st.metric("Total Products", f"{len(df):,}")
    with col2:
        st.metric("Unique Brands", df['brand'].nunique())
    
    st.metric("Average Price", f"₹{df['price'].mean():,.0f}")

# Filter data based on selections
if not df.empty:
    # Convert storage and RAM selections back to numeric
    storage_numeric = [int(s.replace(' GB', '')) for s in storage] if storage else []
    ram_numeric = [int(r.replace(' GB', '')) for r in ram] if ram else []
    
    # Apply filters
    df_selection = df.query(
        "site in @sites and "
        "brand in @brands and "
        "price >= @price_range[0] and price <= @price_range[1] and "
        "network in @networks and "
        "storage in @storage_numeric and "
        "ram in @ram_numeric"
    )
    
    if show_discounts:
        df_selection = df_selection[df_selection['discount_percent'] > 0]
    
    # Main content area
    # Top metrics row
    st.markdown("## 📈 Overview Metrics")
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown("""
            <div class='metric-card'>
                <h3>Filtered Products</h3>
                <div class='value'>{:,}</div>
                <small>{:.1f}% of total</small>
            </div>
        """.format(len(df_selection), (len(df_selection)/len(df))*100), unsafe_allow_html=True)
    
    with col2:
        avg_price = df_selection['price'].mean()
        st.markdown("""
            <div class='metric-card' style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);'>
                <h3>Average Price</h3>
                <div class='value'>₹{:.0f}</div>
                <small>Per device</small>
            </div>
        """.format(avg_price), unsafe_allow_html=True)
    
    with col3:
        avg_discount = df_selection['discount_percent'].mean()
        st.markdown("""
            <div class='metric-card' style='background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);'>
                <h3>Average Discount</h3>
                <div class='value'>{:.1f}%</div>
                <small>On discounted items</small>
            </div>
        """.format(avg_discount), unsafe_allow_html=True)
    
    with col4:
        unique_brands = df_selection['brand'].nunique()
        st.markdown("""
            <div class='metric-card' style='background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);'>
                <h3>Brands Available</h3>
                <div class='value'>{}</div>
                <small>In selection</small>
            </div>
        """.format(unique_brands), unsafe_allow_html=True)
    
    # Charts section
    st.markdown("---")
    st.markdown("## 📊 Visual Analysis")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("### Price Distribution by Category")
        if not df_selection.empty:
            fig_price = px.box(df_selection, x='price_category', y='price', 
                              color='price_category', 
                              title="Price Distribution Across Categories")
            fig_price.update_layout(showlegend=False, height=400)
            st.plotly_chart(fig_price, use_container_width=True)
    
    with col2:
        st.markdown("### Top Brands by Product Count")
        if not df_selection.empty:
            brand_counts = df_selection['brand'].value_counts().head(10)
            fig_brand = px.bar(brand_counts, x=brand_counts.index, y=brand_counts.values,
                              title="Top 10 Brands (Product Count)",
                              color=brand_counts.values,
                              color_continuous_scale='viridis')
            fig_brand.update_layout(height=400, xaxis_tickangle=-45)
            st.plotly_chart(fig_brand, use_container_width=True)
    
    col3, col4 = st.columns(2)
    
    with col3:
        st.markdown("### Processor Brand Distribution")
        if not df_selection.empty:
            processor_counts = df_selection['processor_brand'].value_counts()
            fig_processor = px.pie(processor_counts, values=processor_counts.values, 
                                  names=processor_counts.index,
                                  title="Processor Brand Market Share",
                                  hole=0.4)
            fig_processor.update_layout(height=400)
            st.plotly_chart(fig_processor, use_container_width=True)
    
    with col4:
        st.markdown("### Network Technology Distribution")
        if not df_selection.empty:
            network_counts = df_selection['network'].value_counts()
            fig_network = px.bar(network_counts, x=network_counts.index, y=network_counts.values,
                                title="Network Type Distribution",
                                color=network_counts.index,
                                color_discrete_sequence=px.colors.qualitative.Set2)
            fig_network.update_layout(height=400, showlegend=False)
            st.plotly_chart(fig_network, use_container_width=True)
    
    # Data preview
    st.markdown("---")
    st.markdown("## 📋 Filtered Data Preview")
    
    # Show important columns
    display_cols = ['brand', 'model', 'price', 'old_price', 'discount_percent', 
                   'storage', 'ram', 'network', 'site']
    
    st.dataframe(
        df_selection[display_cols].head(20),
        use_container_width=True,
        hide_index=True
    )
    
    # Download button for filtered data
    csv = df_selection.to_csv(index=False).encode('utf-8')
    st.download_button(
        label="📥 Download Filtered Data (CSV)",
        data=csv,
        file_name="filtered_products.csv",
        mime="text/csv",
        use_container_width=True
    )
    
else:
    st.warning("⚠️ No data available. Please check your data file.")