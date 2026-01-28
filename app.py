import pandas as pd
import streamlit as st
from styles import apply_custom_css, render_header
from sidebar import render_sidebar
from data_manager import (
    load_and_clean_data,
    apply_filters,
    load_installment_data
)
from charts import (
    plot_installment_comparison_matrix, plot_payment_breakdown, plot_price_distribution, plot_top_brands, plot_processor_brand,
    plot_network_distribution, plot_brand_positioning_treemap,
    plot_discount_strategy, plot_spec_price_analysis,
    plot_market_coverage_heatmap, plot_gift_value_analysis,
    plot_product_comparison_radar, plot_warranty_analysis,
    plot_monthly_installment,plot_interest_rate,
    plot_total_payment, plot_overpayment
)

# Page config
st.set_page_config(
    page_title="Web Scraping Analysis",
    page_icon="📈",
    layout="wide",
    initial_sidebar_state="expanded"
)

apply_custom_css()
render_header()

# Load data
df = load_and_clean_data()
df_installment = load_installment_data(df)

if df.empty:
    st.warning("⚠️ No data available. Please check your data file.")
else:
    # Sidebar filters
    sites, brands, price_range, networks, storage, ram, show_discounts = render_sidebar(df)
    
    # Apply filters
    df_selection = apply_filters(df, sites, brands, price_range, networks, storage, ram, show_discounts)
    
    # Overview Metrics
    st.markdown("## 📈 Overview Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    filtered_count = len(df_selection)
    percent = (filtered_count / len(df) * 100) if len(df) > 0 else 0
    avg_price = df_selection['price'].mean() if not df_selection.empty else 0
    avg_discount = df_selection['discount_percent'].mean() if not df_selection.empty else 0
    unique_brands = df_selection['brand'].nunique() if not df_selection.empty else 0
    
    with col1:
        st.markdown(f"""
        <div class='metric-card'>
            <h3>Filtered Products</h3>
            <div class='value'>{filtered_count:,}</div>
            <small>{percent:.1f}% of total</small>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown(f"""
        <div class='metric-card' style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);'>
            <h3>Average Price</h3>
            <div class='value'>E£{avg_price:.0f}</div>
            <small>Per device</small>
        </div>
        """, unsafe_allow_html=True)
    
    with col3:
        st.markdown(f"""
        <div class='metric-card' style='background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);'>
            <h3>Average Discount</h3>
            <div class='value'>{avg_discount:.1f}%</div>
            <small>On discounted items</small>
        </div>
        """, unsafe_allow_html=True)
    
    with col4:
        st.markdown(f"""
        <div class='metric-card' style='background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);'>
            <h3>Brands Available</h3>
            <div class='value'>{unique_brands}</div>
            <small>In selection</small>
        </div>
        """, unsafe_allow_html=True)

    # Insights Dashboard with Tabs (grouped categories)
    st.markdown("---")
    st.markdown("## 📊 Insights Dashboard")

    tab1, tab2, tab3, tab4, tab5, tab6 , tab7 = st.tabs([
        "🌍 Market Overview",
        "🗺️ Brand Positioning",
        "💰 Pricing & Discounts",
        "🎁 Additional Perks",
        "⚔️ Device Comparison",
        "📋 Data Explorer",
        "💳 Installment Plans"
    ])

    # Tab 1: Market Overview
    with tab1:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### 📈 Price Distribution by Brand")
            fig = plot_price_distribution(df_selection)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### 🏷️ Brand Market Share")
            fig = plot_top_brands(df_selection)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
        
        col3, col4 = st.columns(2)
        with col3:
            st.markdown("### ⚙️ Processor Brand Distribution")
            fig = plot_processor_brand(df_selection)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
        
        with col4:
            st.markdown("### 📶 Network Technology Distribution")
            fig = plot_network_distribution(df_selection)
            if fig:
                st.plotly_chart(fig, use_container_width=True)

    # Tab 2: Brand Positioning
    with tab2:
        st.markdown("### 🗺️ Brand Positioning (Price Tiers)")
        fig = plot_brand_positioning_treemap(df_selection)
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        
        st.markdown("### 🧬 Market Coverage & Brand DNA")
        fig = plot_market_coverage_heatmap(df_selection)
        if fig:
            st.plotly_chart(fig, use_container_width=True)

    # Tab 3: Pricing & Discounts
    with tab3:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### 🏷️ Discount Strategy & Price Gaps")
            fig = plot_discount_strategy(df_selection)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            st.markdown("### ⚙️ Spec vs Price Analysis")
            fig = plot_spec_price_analysis(df_selection)
            if fig:
                st.plotly_chart(fig, use_container_width=True)

    # Tab 4: Additional Perks
    with tab4:
        col1, col2 = st.columns(2)
        with col1:
            st.markdown("### 🎁 Gift Bundles by Brand")
            fig = plot_gift_value_analysis(df_selection)
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            
            # Gift table
            df_gift = df_selection[
                df_selection['gift'].notna() & 
                (~df_selection['gift'].astype(str).str.lower().isin(['no gifts', 'no gift', 'none', '', 'nan']))
            ]
            
            if not df_gift.empty:
                st.markdown("### 📋 Quick Look: What are these gifts?")
                st.dataframe(
                    df_gift[['brand', 'device_name', 'gift']], 
                    hide_index=True, 
                    use_container_width=True
                )
        
        with col2:
            st.markdown("### 🛡️ Warranty Coverage by Price Tier")
            fig = plot_warranty_analysis(df_selection)
            if fig:
                st.plotly_chart(fig, use_container_width=True)

    # Tab 5: Device Comparison
    with tab5:
        st.markdown("## ⚔️ Device Comparison Lab")
        selected_devices = st.multiselect(
            "Select devices to compare (2–8 recommended for clear radar)",
            options=df_selection['device_name'].unique(),
            max_selections=10
        )
        fig_radar = plot_product_comparison_radar(df_selection, selected_devices)
        if fig_radar:
            st.plotly_chart(fig_radar, use_container_width=True)
        elif selected_devices:
            st.info("Select at least 2 devices for comparison.")
        else:
            st.info("Select devices from the dropdown above to compare.")

    # Tab 6: Data Explorer
    with tab6:
        st.markdown("## 📋 Filtered Data Preview")
        
        if not df_selection.empty:
            display_cols = [
                'site', 'image_url', 'brand', 'device_name', 'color',
                'ram', 'storage', 'battery', 'rear_camera', 'front_camera',
                'network', 'processor', 'gift', 'warranty',
                'price', 'old_price'
            ]

            st.data_editor(
                df_selection[display_cols],
                use_container_width=True,
                hide_index=True,
                disabled=True,
                column_config={
                    "image_url": st.column_config.ImageColumn("Image", help="Product image", width="small"),
                    "ram": st.column_config.NumberColumn("RAM", format="%d GB"),
                    "storage": st.column_config.NumberColumn("Storage", format="%d GB"),
                    "battery": st.column_config.NumberColumn("Battery", format="%d mAh"),
                    "rear_camera": st.column_config.NumberColumn("Rear Cam", format="%d MP"),
                    "front_camera": st.column_config.NumberColumn("Front Cam", format="%d MP"),
                    "price": st.column_config.NumberColumn("Price", format="E£ %.0f"),
                    "old_price": st.column_config.NumberColumn("Old Price", format="E£ %.0f"),
                }
            )

            csv = df_selection.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Download Filtered Data (CSV)",
                data=csv,
                file_name="filtered_products.csv",
                mime="text/csv",
                use_container_width=True
            )
        else:
            st.info("No products match the current filters.")
            # 4. New tab content

        with tab7:
            st.markdown("## 💳 Installment Plans Analysis")
    
            if df_installment.empty:
                st.info("No installment data loaded. Make sure 'installments_flat.csv' is in the app folder.")
            else:
        
        # Section 1: Site Selection
                st.markdown("### 🏪 Select E-commerce Site")
        
        # Show ALL available sites from installment data (not filtered by main data)
                available_sites = sorted(df_installment['site'].unique())
        
                if not available_sites:
                 st.info("No installment data available.")
                else:
                    selected_site = st.selectbox(
                    "Choose a site to analyze installment plans",
                    available_sites,
                    index=0,
                    help="Select an e-commerce site to see their installment offerings"
                )
            
                # Get installment data for selected site
                df_site = df_installment[df_installment['site'] == selected_site]
            
                if df_site.empty:
                    st.info(f"No installment plans found for {selected_site}.")
                else:
                    # Section 2: Device Selection
                    st.markdown("### 📱 Select Devices to Compare")
                
                    # Get unique devices for this site
                    available_devices = sorted(df_site['device_name'].unique())
                
                    if not available_devices:
                     st.info(f"No devices with installment plans on {selected_site}.")
                    else:
                        # Device selection with better defaults
                        default_count = min(4, len(available_devices))
                        selected_devices = st.multiselect(
                        "Choose devices to analyze (select 1-5 for best visualization)",
                        options=available_devices,
                        default=available_devices[:default_count],
                        help="Select multiple devices to compare their installment plans"
                        )
                    
                        if not selected_devices:
                            st.info("Please select at least one device to analyze.")
                        else:
                            # Filter data for selected devices
                            df_plot = df_site[df_site['device_name'].isin(selected_devices)].copy()
                            df_plot = df_plot.sort_values(['device_name', 'months_num'])
                        
                            # Data quality check
                            missing_cash = df_plot['cash_price'].isna().sum()
                            if missing_cash > 0:
                                st.warning(f"⚠️ Cash price missing for {missing_cash} installment plan(s). Overpayment % cannot be calculated for these.")

                            # Section 3: Key Metrics
                            st.markdown("### 📊 Key Insights")
                        
                            # Calculate metrics
                            col1, col2, col3 = st.columns(3)
                        
                            with col1:
                                # Average monthly payment for 12 months
                                df_12m = df_plot[df_plot['months_num'] == 12]
                                avg_12m = df_12m['monthly_payment'].mean() if not df_12m.empty else 0
                                st.metric(
                                "Avg 12-month Installment",
                                f"E£{avg_12m:,.0f}",
                                help="Average monthly payment for 12-month plans"
                                )
                        
                            with col2:
                                # Average interest rate (where available)
                                valid_rates = df_plot['interest_rate'].dropna()
                                avg_rate = valid_rates.mean() if not valid_rates.empty else "N/A"
                                if isinstance(avg_rate, float):
                                    st.metric(
                                        "Avg Interest Rate",
                                        f"{avg_rate:.1f}%",
                                        delta=None,
                                        help="Average advertised interest rate across all durations"
                                    )
                                else:
                                    st.metric("Avg Interest Rate", "N/A")
                        
                            with col3:
                                # Best deal (lowest overpayment % for 12 months)
                                df_best = df_plot[df_plot['months_num'] == 12]
                                df_best = df_best[df_best['overpayment_percent'].notna()]
                                if not df_best.empty:
                                    best_idx = df_best['overpayment_percent'].idxmin()
                                    best = df_best.loc[best_idx]
                                    st.metric(
                                        "Best 12-Month Deal",
                                        f"{best['device_name'][:20]}...",
                                        delta=f"-{best['overpayment_percent']:.1f}%",
                                        help="Device with lowest extra cost for 12-month plan"
                                    )
                                else:
                                    st.metric("Best Deal", "N/A")
                        
                            # Section 4: Interactive Charts
                            st.markdown("### 📈 Visual Analysis")
                        
                            # Chart 1: Monthly Installments
                            col1, col2 = st.columns(2)
                            with col1:
                                fig_monthly = plot_monthly_installment(df_plot)
                                if fig_monthly:
                                    st.plotly_chart(fig_monthly, use_container_width=True)
                                else:
                                    st.info("No monthly installment data to display.")
                        
                            # Chart 2: Total Payment
                            with col2:
                                fig_total = plot_total_payment(df_plot)
                                if fig_total:
                                    st.plotly_chart(fig_total, use_container_width=True)
                                else:
                                    st.info("No total payment data to display.")
                        
                            # Chart 3: Interest Rates (if available)
                            col3, col4 = st.columns(2)
                            with col3:
                                fig_rate = plot_interest_rate(df_plot)
                                if fig_rate:
                                    st.plotly_chart(fig_rate, use_container_width=True)
                                else:
                                    st.info("No interest rate data available for selected devices.")
                        
                            # Chart 4: Overpayment Analysis
                            with col4:
                                fig_over = plot_overpayment(df_plot)
                                if fig_over:
                                    st.plotly_chart(fig_over, use_container_width=True)
                                else:
                                    st.info("Overpayment analysis not available (cash price missing).")
                        
                            # Additional visualizations if data is good
                            if len(selected_devices) <= 6 and not df_plot['overpayment_percent'].isna().all():
                                st.markdown("### 🎯 Cost Comparison Matrix")
                                fig_matrix = plot_installment_comparison_matrix(df_plot)
                                if fig_matrix:
                                 st.plotly_chart(fig_matrix, use_container_width=True)
                        
                            # Payment Breakdown for single device
                            if len(selected_devices) == 1:
                                st.markdown("### 💰 Payment Breakdown")
                                fig_breakdown = plot_payment_breakdown(df_plot, selected_devices[0])
                                if fig_breakdown:
                                    st.plotly_chart(fig_breakdown, use_container_width=True)
                        
                            # Section 5: Detailed Data Table
                            st.markdown("### 📋 Detailed Installment Plans")
                        
                            # Prepare display columns
                            display_cols = [
                                'site', 'brand', 'device_name', 'months_num', 'monthly_payment',
                                'interest_rate', 'cash_price', 'total_payment', 'overpayment_percent'
                            ]
                        
                            rename_map = {
                                'site': 'Site',
                                'brand': 'Brand',
                                'device_name': 'Device',
                                'months_num': 'Months',
                                'monthly_payment': 'Monthly (EGP)',
                                'interest_rate': 'Rate (%)',
                                'cash_price': 'Cash Price (EGP)',
                                'total_payment': 'Total Paid (EGP)',
                                'overpayment_percent': 'Extra Cost (%)'
                            }
                        
                            table_df = df_plot[display_cols].rename(columns=rename_map)
                        
                            # Formatting
                            def format_currency(val):
                                return f"E£{val:,.0f}" if pd.notna(val) else ""
                        
                            def format_percent(val):
                                return f"{val:.2f}%" if pd.notna(val) else ""
                        
                            # Apply formatting
                            table_df['Monthly (EGP)'] = table_df['Monthly (EGP)'].apply(
                                lambda x: f"E£{x:,.0f}" if pd.notna(x) else ""
                            )
                            table_df['Cash Price (EGP)'] = table_df['Cash Price (EGP)'].apply(
                                lambda x: f"E£{x:,.0f}" if pd.notna(x) else ""
                            )
                            table_df['Total Paid (EGP)'] = table_df['Total Paid (EGP)'].apply(
                                lambda x: f"E£{x:,.0f}" if pd.notna(x) else ""
                            )
                            table_df['Rate (%)'] = table_df['Rate (%)'].apply(
                                lambda x: f"{x:.2f}%" if pd.notna(x) else ""
                            )
                            table_df['Extra Cost (%)'] = table_df['Extra Cost (%)'].apply(
                                lambda x: f"{x:.2f}%" if pd.notna(x) else ""
                            )
                        
                            # Display with column configuration
                            st.dataframe(
                                table_df,
                                use_container_width=True,
                                hide_index=True,
                                column_config={
                                    "Site": st.column_config.TextColumn("Site", width="small"),
                                    "Brand": st.column_config.TextColumn("Brand", width="small"),
                                    "Device": st.column_config.TextColumn("Device"),
                                    "Months": st.column_config.NumberColumn("Months", format="%d"),
                                    "Monthly (EGP)": st.column_config.TextColumn("Monthly"),
                                    "Rate (%)": st.column_config.TextColumn("Rate"),
                                    "Cash Price (EGP)": st.column_config.TextColumn("Cash Price"),
                                    "Total Paid (EGP)": st.column_config.TextColumn("Total Paid"),
                                    "Extra Cost (%)": st.column_config.TextColumn("Extra Cost")
                                }
                            )
                        
                            # Download button
                            csv = df_plot.to_csv(index=False).encode('utf-8')
                            st.download_button(
                                label="📥 Download Installment Data (CSV)",
                                data=csv,
                                file_name=f"installment_plans_{selected_site}.csv",
                                mime="text/csv",
                                use_container_width=True
                            )
                        
                            # Section 6: Recommendations
                            if len(selected_devices) >= 2:
                                st.markdown("### 💡 Smart Recommendations")
                            
                            # Find best option for each duration
                            durations = sorted(df_plot['months_num'].unique())
                            
                            for duration in durations[:3]:  # Show top 3 durations
                                df_duration = df_plot[df_plot['months_num'] == duration]
                                df_duration = df_duration[df_duration['overpayment_percent'].notna()]
                                
                                if not df_duration.empty:
                                    best_idx = df_duration['overpayment_percent'].idxmin()
                                    best_device = df_duration.loc[best_idx]
                                    
                                    col1, col2, col3 = st.columns([2, 1, 1])
                                    with col1:
                                        st.write(f"**{duration} months:** {best_device['device_name']}")
                                    with col2:
                                        st.write(f"Monthly: E£{best_device['monthly_payment']:,.0f}")
                                    with col3:
                                        st.write(f"Extra Cost: {best_device['overpayment_percent']:.1f}%")