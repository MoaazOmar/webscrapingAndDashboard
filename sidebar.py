import streamlit as st

def render_sidebar(df):
    with st.sidebar:
        # Sidebar header
        st.markdown("""
        <div style='text-align: center; margin-bottom: 2rem;'>
            <h2 style='color: white; margin-bottom: 0.5rem;'>📊 Filters</h2>
            <div style='height: 3px; background: linear-gradient(90deg, #667eea 0%, #764ba2 100%); 
                        width: 80%; margin: 0 auto; border-radius: 2px;'></div>
        </div>
        """, unsafe_allow_html=True)
    
        # Site
        st.markdown('<div class="filter-section">🌐 Select Site</div>', unsafe_allow_html=True)
        sites = st.multiselect(
            "Choose websites:",
            options=sorted(df['site'].unique()),
            default=sorted(df['site'].unique()),
            label_visibility="collapsed"
        )
        
        # Brand
        st.markdown('<div class="filter-section">🏷️ Select Brand</div>', unsafe_allow_html=True)
        brands = st.multiselect(
            "Choose brands:",
            options=sorted(df['brand'].unique()),
            default=sorted(df['brand'].unique()),
            label_visibility="collapsed"
        )
        
        # Price range
        st.markdown('<div class="filter-section">💰 Price Range</div>', unsafe_allow_html=True)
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
        
        # Network
        st.markdown('<div class="filter-section">📶 Network Type</div>', unsafe_allow_html=True)
        networks = st.multiselect(
            "Select network types:",
            options=sorted(df['network'].unique().tolist()),
            default=sorted(df['network'].unique().tolist()),
            label_visibility="collapsed"
        )
        
        # Storage & RAM side by side
        col1, col2 = st.columns(2)
        with col1:
            st.markdown('<div class="filter-section">💾 Storage</div>', unsafe_allow_html=True)
            storage_options = sorted(df['storage'].dropna().unique())
            storage_options_str = [f"{int(r)} GB" for r in storage_options]
            storage = st.multiselect(
                "Select storage:",
                options=storage_options_str,
                default=storage_options_str,
                label_visibility="collapsed"
            )
        
        with col2:
            st.markdown('<div class="filter-section">⚡ RAM</div>', unsafe_allow_html=True)
            ram_options = sorted(df['ram'].dropna().unique())
            ram_options_str = [f"{int(r)} GB" for r in ram_options]
            ram = st.multiselect(
                "Select RAM:",
                options=ram_options_str,
                default=ram_options_str,
                label_visibility="collapsed"
            )
        
        # Discounted only
        st.markdown('<div class="filter-section">🎯 Show Only Discounted Items</div>', unsafe_allow_html=True)
        show_discounts = st.checkbox("Show Only Discounted Items", False)
        
        # Reset button
        if st.button("🔄 Reset All Filters", use_container_width=True):
            st.rerun()
        
        # Quick stats
        st.markdown("---")
        st.markdown('<div style="color: white; text-align: center;">### 📊 Quick Stats</div>', unsafe_allow_html=True)
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Products", f"{len(df):,}")
        with col2:
            st.metric("Unique Brands", df['brand'].nunique())
        st.metric("Average Price", f"₹{df['price'].mean():,.0f}")
    
    return sites, brands, price_range, networks, storage, ram, show_discounts