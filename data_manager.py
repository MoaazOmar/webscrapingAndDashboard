import pandas as pd
import numpy as np
import streamlit as st
import os

@st.cache_data
def load_and_clean_data():
    try:
        df = pd.read_csv('df_products (3).csv')
        
        # Numeric conversions
        df['price'] = pd.to_numeric(df['price'], errors='coerce')
        df['old_price'] = pd.to_numeric(df['old_price'], errors='coerce')
        df['storage'] = pd.to_numeric(df['storage'], errors='coerce')
        df['ram'] = pd.to_numeric(df['ram'], errors='coerce')
        df['battery'] = pd.to_numeric(df['battery'], errors='coerce')
        df['rear_camera'] = pd.to_numeric(df['rear_camera'], errors='coerce')
        df['front_camera'] = pd.to_numeric(df['front_camera'], errors='coerce')
        df['screen_size'] = pd.to_numeric(df['screen_size'], errors='coerce')
        
        # Discount percent
        df['discount_percent'] = np.where(
            df['old_price'] > 0,
            ((df['old_price'] - df['price']) / df['old_price']) * 100,
            0
        )
        
        # Price category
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
        
        # Processor brand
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
        
        # Battery category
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
        
        # Network cleanup
        df['network'] = df['network'].where(df['network'].str.contains('4G|5G', case=False, na=False))
        df['network'] = df['network'].str.replace(' LTE', '', regex=False)
        df['network'] = df['network'].fillna('4G')
        
        return df
    except Exception as e:
        st.error(f"Error loading data: {e}")
        return pd.DataFrame()

def apply_filters(df, sites, brands, price_range, networks, storage, ram, show_discounts):
    # Convert storage/ram strings to numeric
    storage_num = [int(s.replace(' GB', '')) for s in storage] if storage else []
    ram_num = [int(r.replace(' GB', '')) for r in ram] if ram else []
    
    # Apply all filters using boolean indexing (safe with empty lists)
    df_filtered = df[
        df['site'].isin(sites) &
        df['brand'].isin(brands) &
        df['price'].between(price_range[0], price_range[1]) &
        df['network'].isin(networks) &
        df['storage'].isin(storage_num) &
        df['ram'].isin(ram_num)
    ]
    
    if show_discounts:
        df_filtered = df_filtered[df_filtered['discount_percent'] > 0]
    
    return df_filtered

def load_installment_data(main_df):
    """
    Load and clean installment data from 'installments_flat.csv'.
    Handles multiple sites (B.Tech, Raya, etc.), N/A rates, and merges cash price.
    """
    file_path = "installments_flat.csv"  # Change if filename differs
    
    if not os.path.exists(file_path):
        st.warning("⚠️ installments_flat.csv not found in the app folder.")
        return pd.DataFrame()
    
    try:
        df_inst = pd.read_csv(file_path)
        
        # Drop URL as requested
        df_inst = df_inst.drop(columns=['url'], errors='ignore')
        
        # Extract numeric months
        df_inst['months_num'] = df_inst['months'].str.extract(r'(\d+)').astype(int)
        
        # Clean monthly installment (remove EGP, commas, spaces)
        df_inst['monthly_payment'] = (
            df_inst['installment']
            .str.replace(r'EGP\s*', '', regex=True)
            .str.replace(',', '')
            .str.strip()
            .astype(float)
        )
        
        # Clean interest rate (N/A → NaN)
        df_inst['interest_rate'] = df_inst['rate'].replace('N/A', np.nan)
        df_inst['interest_rate'] = pd.to_numeric(
            df_inst['interest_rate'].str.replace('%', ''), errors='coerce'
        )
        
        # Normalize device_name for better matching with main dataframe
        df_inst['device_key'] = df_inst['device_name'].str.lower().str.strip()
        main_df_normalized = main_df.copy()
        main_df_normalized['device_key'] = main_df_normalized['device_name'].str.lower().str.strip()
        
        # Get the cheapest cash price per device + brand (across all sites)
        cash_prices = (
            main_df_normalized
            .groupby(['device_key', 'brand'])['price']
            .min()
            .reset_index()
            .rename(columns={'price': 'cash_price'})
        )
        
        # Merge cash price
        df_inst = df_inst.merge(cash_prices, on=['device_key', 'brand'], how='left')
        
        # Drop temporary key
        df_inst = df_inst.drop(columns=['device_key'])
        
        # Key calculations
        df_inst['total_payment'] = df_inst['monthly_payment'] * df_inst['months_num']
        
        df_inst['overpayment'] = df_inst['total_payment'] - df_inst['cash_price']
        df_inst['overpayment_percent'] = (
            (df_inst['overpayment'] / df_inst['cash_price']) * 100
        ).round(2)
        
        # Set overpayment % to NaN where cash price is missing
        df_inst.loc[df_inst['cash_price'].isna(), ['overpayment', 'overpayment_percent']] = np.nan
        
        return df_inst
    
    except Exception as e:
        st.error(f"Error loading installment data: {e}")
        return pd.DataFrame()
