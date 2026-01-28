import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def plot_price_distribution(df_selection):
    if df_selection.empty:
        return None
    fig = px.box(df_selection, x='brand', y='price', color='brand',
                 title="Price Distribution Across Brands")
    fig.update_layout(showlegend=False, height=600 , xaxis_tickangle=-45)
    return fig

# def plot_top_brands(df_selection):
#     if df_selection.empty:
#         return None
#     brand_counts = df_selection['brand'].value_counts().head(10)
#     fig = px.bar(brand_counts, x=brand_counts.index, y=brand_counts.values,
#                  title="Top 10 Brands (Product Count)",
#                  color=brand_counts.values, color_continuous_scale='viridis')
#     fig.update_layout(height=600, xaxis_tickangle=-45)
#     return fig
# def plot_top_brands_avg_price(df_selection):
#     if df_selection.empty:
#         return None
#     brand_counts = df_selection['brand'].value_counts().head(10)
def plot_top_brands(df_selection):
    if df_selection.empty:
        return None
    
    # تصحيح الخطأ المطبعي وحساب أعلى 10 براندات
    brand_counts = df_selection['brand'].value_counts().head(10)
    top_brands = brand_counts.index.tolist()
    
    bar_values = brand_counts.values
    # حساب المتوسط فقط للبراندات الظاهرة في الرسم
    avg_price_per_brand = df_selection[df_selection['brand'].isin(top_brands)].groupby('brand')['price'].mean().reindex(top_brands)

    fig = go.Figure()

    # الأعمدة - عدد المنتجات
    fig.add_trace(go.Bar(
        x=top_brands,
        y=bar_values,
        name='Product Count',
        marker=dict(
            color=bar_values, # اللون بيعتمد على عدد الأجهزة
            colorscale='Viridis', # ممكن تختار 'Reds', 'Blues', 'Viridis', 'Plasma'
            showscale=False # عشان ما يظهرش شريط الألوان الجانبي ويزحم الشارت
        ),
        yaxis='y1'
    ))
    # الخط - متوسط السعر
    fig.add_trace(go.Scatter(
        x=top_brands,
        y=avg_price_per_brand,
        name='Average Price',
        mode='lines+markers',
        line=dict(color='crimson', width=3),
        yaxis='y2',
        hovertemplate="Brand: %{x}<br>Avg Price: %{y:,.0f} EGP<extra></extra>" # إضافة علامة العملة وتنسيق الرقم
    ))

    fig.update_layout(
        title='Top 10 Brands - Product Count & Avg Price',
        xaxis_title='Brand',
        yaxis=dict(title='Product Count', showgrid=False),
        yaxis2=dict(
            title='Average Price (EGP)',
            overlaying='y',
            side='right',
            showgrid=True # بنخلي الشبكة للمحور ده عشان نعرف نقرأ السعر صح
        ),
        height=600,
        xaxis_tickangle=-45,
        legend=dict(y=1.1, orientation='h'),
        hovermode="x unified" # دي بتخلي "البتاع" يظهر لكل القيم في نفس اللحظة لما تقف على البراند
    )

    return fig    

def plot_processor_brand(df_selection):
    if df_selection.empty:
        return None
    processor_counts = df_selection['processor_brand'].value_counts()
    fig = px.pie(processor_counts, values=processor_counts.values, names=processor_counts.index,
                 title="Processor Brand Market Share", hole=0.4)
    fig.update_layout(height=400)
    return fig

def plot_network_distribution(df_selection):
    if df_selection.empty:
        return None
    network_counts = df_selection['network'].value_counts()
    fig = px.bar(network_counts, x=network_counts.index, y=network_counts.values,
                 title="Network Type Distribution",
                 color=network_counts.index, color_discrete_sequence=px.colors.qualitative.Set2)
    fig.update_layout(height=400, showlegend=False)
    return fig


def plot_brand_positioning_treemap(df_selection):
    def categorize_price(p):
        if p < 10000: return 'Budget (<10k)'
        elif p < 30000: return 'Mid-Range (10k-30k)'
        else: return 'Flagship (>30k)'
    df_selection['price_tier'] = df_selection['price'].apply(categorize_price)

    fig = px.treemap(df_selection , path=[px.Constant("All Brands"), 'brand', 'price_tier'], 
                                values='price',
                                color='price',
                                color_continuous_scale='RdBu',
                                title='Market Positioning: Brand > Price Tier')
    return fig

def plot_discount_strategy(df_selection):
    if df_selection.empty:
        return None
    discount_stats = df_selection.groupby('brand').agg({
        'price': 'mean',
        'old_price': 'mean',
        'discount_percent': 'mean'
    }).reset_index().sort_values('discount_percent', ascending=False).head(10)

    fig = go.Figure()
    # bar showing discount price
    fig.add_trace(go.Bar(
        x=discount_stats['brand'],
        y=discount_stats['price'],
        name='Current Price',
        marker_color='#4facfe'
    ))

    # bar showing the real price before discount
    fig.add_trace(go.Bar(
        x=discount_stats['brand'],
        y=discount_stats['old_price'],
        name='Original Price',
        marker_color='#f5576c',
        opacity=0.4
    ))
    # scatter showing discount percent 
    fig.add_trace(go.Scatter(
        x=discount_stats['brand'],
        y=discount_stats['discount_percent'],
        name='Avg Discount %',
        yaxis='y2',
        mode='lines+markers',
        line=dict(color='yellow', width=3)
    ))
    fig.update_layout(
        title='Discount Strategy by Brand',
        xaxis_title='Brand',
        yaxis=dict(title='Price (EGP)'),
        yaxis2=dict(title='Discount %', overlaying='y', side='right', range=[0, 100]),
        barmode='overlay', # بيخلي الأعمدة فوق بعض عشان تشوف الفرق (الخصم)
        legend=dict(orientation='h', y=1.1)
    )
    return fig


def plot_spec_price_analysis(df_selection):
    if df_selection.empty:
        return None
    
    df_plot = df_selection.copy()
    # تحويل الرامات لرقم والتخلص من أي قيم غير صحيحة
    df_plot['ram'] = pd.to_numeric(df_plot['ram'], errors='coerce').fillna(0)
    # تحويل المساحة لرقم عشان حجم النقطة يظبط
    df_plot['storage'] = pd.to_numeric(df_plot['storage'], errors='coerce').fillna(0)
    
    fig = px.scatter(
        df_plot,
        x="price",
        y="ram",
        color="network", 
        size="storage",  
        hover_name="device_name",
        hover_data=['brand', 'price'],
        title="Spec Premium: Price vs. RAM (Colored by Network)",
        labels={"price": "Price (EGP)", "ram": "RAM (GB)"},
        template="plotly_dark",
        trendline="ols" # لو لسه فيه مشكلة امسح السطر ده مؤقتاً
    )
    
    fig.update_layout(height=600)
    return fig

def plot_market_coverage_heatmap(df_selection):
    if df_selection.empty:
        return None
    df_heat = df_selection.copy()
    # filter the data and convert it numeric 
    df_heat['ram'] = pd.to_numeric(df_heat['ram'], errors='coerce').fillna(0)
    df_heat['storage'] = pd.to_numeric(df_heat['storage'], errors='coerce').fillna(0)
    # showing the advandages of the devices
    df_heat['Has 5G'] = df_heat['network'].str.contains('5G', na=False).astype(int)
    df_heat['High RAM (>=8GB)'] = (df_heat['ram'] >= 8).astype(int)
    df_heat['High Storage (>=128GB)'] = (df_heat['storage'] >= 128).astype(int)
    df_heat['Has Warranty'] = df_heat['warranty'].str.contains('Year|Month', na=False).astype(int)
    # collect the data 
    heatmap_data = df_heat.groupby('brand')[['Has 5G', 'High RAM (>=8GB)', 'High Storage (>=128GB)', 'Has Warranty']].mean() * 100
    fig = px.imshow(
        heatmap_data,
        labels=dict(x="Feature", y="Brand", color="Coverage %"),
        x=heatmap_data.columns,
        y=heatmap_data.index,
        color_continuous_scale='YlGnBu',
        title="Market Coverage: Brand DNA & Feature Proliferation"
    )
    fig.update_layout(height=900 , width = 1200)
    return fig

def plot_warranty_analysis(df_selection):
    if df_selection.empty:
        return None
    df_war = df_selection.copy()
    df_war['Warranty Status'] = df_war['warranty'].apply(
        lambda x: 'With Warranty' if any(word in str(x) for word in ['Year', 'Month', 'ضمان']) else 'No Warranty'
    )
    war_stats = df_war.groupby(['price_tier', 'Warranty Status']).size().reset_index(name='Count')
    fig = px.bar(
        war_stats, 
        x='price_tier', 
        y='Count', 
        color='Warranty Status',
        title="Warranty Coverage by Price Tier",
        barmode='stack',
        color_discrete_map={'With Warranty': '#2ecc71', 'No Warranty': '#e74c3c'}
    )
    return fig


def plot_product_comparison_radar(df_selection, selected_devices):
    if not selected_devices or len(selected_devices) < 2:
        return None
    
    # 1. فلترة البيانات
    compare_df = df_selection[df_selection['device_name'].isin(selected_devices)].copy()
    
    # 2. اللوجيك اللي طلبتة: التفرقة بالاسم والرام والمساحة (عشان الموديل ميكررش نفسه)
    # بناخد متوسط السعر لو فيه تكرار كربوني، وبنحافظ على الهوية
    compare_df = compare_df.groupby(['brand', 'device_name', 'ram', 'storage']).agg({
        'price': 'mean',
        'discount_percent': 'mean'
    }).reset_index()

    fig = go.Figure()

    for _, row in compare_df.iterrows():
        row['discount_percent'] = row['discount_percent'] if not pd.isna(row['discount_percent']) else 0
        # --- توحيد المقاسات (Scaling) عشان الرسمة تطلع "عدلة" ---
        # السعر: (أرخص سعر / سعر الموبايل الحالي) * 100 -> عشان الموبايل الأرخص ياخد سكور أعلى
        price_score = (df_selection['price'].min() / row['price']) * 100
        
        # الرامات: (رامات الموبايل / أعلى رامات في الداتا) * 100
        ram_score = (row['ram'] / df_selection['ram'].max()) * 100
        
        # المساحة: (مساحة الموبايل / أعلى مساحة في الداتا) * 100
        storage_score = (row['storage'] / df_selection['storage'].max()) * 100
        
        # الخصم: هو أصلاً من 0 لـ 100
        discount_score = row['discount_percent']

        # اسم الجهاز اللي هيظهر في الجنب (اسم + رام + مساحة)
        label = f"{row['device_name']} ({row['ram']}G/{row['storage']}G)"

        fig.add_trace(go.Scatterpolar(
            r=[price_score, ram_score, storage_score, discount_score],
            theta=['Price Value', 'RAM Power', 'Storage Space', 'Discount %'],
            fill='toself',
            name=label
        ))

    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])), # المقاس ثابت من 0 لـ 100
        title="⚔️ Battle of Specs: Head-to-Head",
        template="plotly_dark"
    )
    return fig






def plot_gift_value_analysis(df):
    if df.empty or 'gift' not in df.columns:
        return None
    
    # 1. تنظيف البيانات (مسافات وتحويل لنص صغير عشان المقارنة)
    df['gift_clean'] = df['gift'].fillna('').astype(str).str.strip().str.lower()
    
    # 2. الفلتر "القوي": هات لي كل اللي مش "no gifts" ومش فاضي
    # بنستبعد الكلمات اللي بتدل إن مفيش هدية
    no_gift_labels = ['no gifts', 'no gift', 'none', 'nan', '', 'no']
    df_gift = df[~df['gift_clean'].isin(no_gift_labels)].copy()
    
    if df_gift.empty:
        return None
    
    # 3. تجميع البيانات لكل براند
    gift_counts = df_gift.groupby('brand').size().reset_index(name='Gift Models')
    gift_counts = gift_counts.sort_values('Gift Models', ascending=False)

    # 4. رسم الشارت
    fig = px.bar(
        gift_counts, 
        x='brand', 
        y='Gift Models',
        title="🎁 Real Gift Bundles by Brand (Excluding 'No Gifts')",
        color='Gift Models',
        color_continuous_scale='Reds',
        text_auto=True
    )
    
    fig.update_layout(xaxis_title="Brand", yaxis_title="Number of Bundled Offers")
    return fig

# Installment 
def plot_monthly_installment(df_inst):
    if df_inst.empty:
        return None
    
    fig = px.line(
        df_inst.sort_values('months_num'),
        x='months_num',
        y='monthly_payment',
        color='device_name',
        line_group='device_name',
        markers=True,
        facet_col='site',
        facet_col_wrap=2,
        title="Monthly Installment Amount by Duration",
        labels={'months_num': 'Months', 'monthly_payment': 'Monthly Payment (EGP)'}
    )
    fig.update_layout(height=600)
    return fig

def plot_interest_rate(df_inst):
    if df_inst.empty or df_inst['interest_rate'].isna().all():
        return None
        
    fig = px.line(
        df_inst.dropna(subset=['interest_rate']).sort_values('months_num'),
        x='months_num',
        y='interest_rate',
        color='device_name',
        markers=True,
        facet_col='site',
        facet_col_wrap=2,
        title="Advertised Interest Rate by Duration (where available)",
        labels={'months_num': 'Months', 'interest_rate': 'Interest Rate (%)'}
    )
    fig.update_layout(height=600)
    return fig

def plot_total_payment(df_inst):
    if df_inst.empty:
        return None
    
    fig = px.line(
        df_inst.sort_values('months_num'),
        x='months_num',
        y='total_payment',
        color='device_name',
        markers=True,
        facet_col='site',
        facet_col_wrap=2,
        hover_data=['cash_price'],
        title="Total Amount Paid (Including Interest)",
        labels={'months_num': 'Months', 'total_payment': 'Total Paid (EGP)', 'cash_price': 'Cash Price'}
    )
    fig.update_layout(height=600)
    return fig

def plot_overpayment(df_inst):
    if df_inst.empty or df_inst['overpayment_percent'].isna().all():
        return None
    
    df_valid = df_inst.dropna(subset=['overpayment_percent'])
    
    fig = px.line(
        df_valid.sort_values('months_num'),
        x='months_num',
        y='overpayment_percent',
        color='device_name',
        markers=True,
        facet_col='site',
        facet_col_wrap=2,
        title="Extra Cost vs Cash Price (%)",
        labels={'months_num': 'Months', 'overpayment_percent': 'Extra Cost (%)'}
    )
    fig.update_layout(height=600)
    return fig
def plot_monthly_installment(df_inst):
    if df_inst.empty:
        return None
    
    fig = px.line(
        df_inst.sort_values('months_num'),
        x='months_num',
        y='monthly_payment',
        color='device_name',
        line_group='device_name',
        markers=True,
        facet_col='site',
        facet_col_wrap=2,
        title="Monthly Installment Amount by Duration",
        labels={'months_num': 'Months', 'monthly_payment': 'Monthly Payment (EGP)'}
    )
    fig.update_layout(height=600)
    return fig

def plot_installment_comparison_matrix(df_inst):
    """Heatmap showing overpayment % across devices and durations"""
    if df_inst.empty:
        return None
    
    # Pivot data
    pivot = df_inst.pivot_table(
        index='device_name',
        columns='months_num',
        values='overpayment_percent',
        aggfunc='first'
    )
    
    fig = px.imshow(
        pivot,
        title="Extra Cost % by Device and Duration",
        color_continuous_scale='RdBu_r',  # Red for high, blue for low
        aspect="auto"
    )
    fig.update_layout(height=400)
    return fig
def plot_payment_breakdown(df_inst, selected_device):
    """Stacked bar showing principal vs interest"""
    device_data = df_inst[df_inst['device_name'] == selected_device]
    
    if device_data.empty:
        return None
    
    # Calculate interest amount
    device_data['interest_amount'] = device_data['total_payment'] - device_data['cash_price']
    
    fig = go.Figure()
    for _, row in device_data.iterrows():
        fig.add_trace(go.Bar(
            name=f"{row['months_num']} months",
            x=['Payment Breakdown'],
            y=[row['cash_price']],
            marker_color='blue',
            hovertemplate=f"Principal: EGP {row['cash_price']:,.0f}<br>"
        ))
        fig.add_trace(go.Bar(
            name=f"{row['months_num']} months",
            x=['Payment Breakdown'],
            y=[row['interest_amount']],
            marker_color='red',
            hovertemplate=f"Interest: EGP {row['interest_amount']:,.0f}<br>"
                          f"Rate: {row['interest_rate']}%"
        ))
    
    fig.update_layout(barmode='stack', title=f"Payment Breakdown: {selected_device}")
    return fig