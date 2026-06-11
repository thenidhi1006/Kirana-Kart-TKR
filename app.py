import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import random
import webbrowser

# ==================== PAGE CONFIG ====================
st.set_page_config(page_title="KiranaSmart Pro", page_icon="🛒", layout="wide")

# ==================== DATA FUNCTIONS ====================
@st.cache_data(ttl=300)
def load_shops_data():
    """Generate shops data with realistic variations"""
    shops = pd.DataFrame({
        "Shop ID": ["K001", "K002", "K003", "W001", "W002", "K004", "K005"],
        "Shop Name": [
            "Family Kirana – Ameerpet",
            "Reliance Kirana – Kukatpally", 
            "Local Mart – Dilsukhnagar",
            "Blinkit Warehouse",
            "Zepto Dark Store",
            "Premium Store – Gachibowli",
            "Daily Needs – Madhapur"
        ],
        "Address": [
            "Shop No 12, Ameerpet Main Road, Hyderabad",
            "Near Metro Station, Kukatpally, Hyderabad",
            "Dilsukhnagar Main Road, Hyderabad",
            "Hi-Tech City, Hyderabad Warehouse",
            "Financial District, Hyderabad",
            "Gachibowli Circle, Hyderabad",
            "Madhapur Road, Hyderabad"
        ],
        "Latitude": [17.4375, 17.4849, 17.3713, 17.4401, 17.4483, 17.4400, 17.4480],
        "Longitude": [78.4483, 78.4136, 78.5325, 78.4422, 78.4567, 78.3498, 78.3911],
        "Type": ["Kirana", "Kirana", "Kirana", "Warehouse", "Warehouse", "Kirana", "Kirana"],
        "Trust Rating": [4.8, 4.6, 4.7, 4.2, 4.1, 4.9, 4.5],
        "Delivery Fee": [0, 10, 0, 25, 20, 5, 0],
        "Min Order": [50, 100, 80, 0, 0, 150, 60],
        "Open 24x7": [True, False, False, True, True, True, False],
        "Years Active": [15, 8, 12, 3, 2, 20, 5],
        "Phone": ["+91 98765 43210", "+91 98765 43211", "+91 98765 43212", 
                  "1800 123 4567", "1800 123 4568", "+91 98765 43213", "+91 98765 43214"],
        "WhatsApp": ["+91 98765 43210", "+91 98765 43211", "+91 98765 43212",
                     "Not Available", "Not Available", "+91 98765 43213", "+91 98765 43214"]
    })
    
    # Add delivery times based on current hour
    hour = datetime.now().hour
    if (12 <= hour < 14) or (18 <= hour < 21):
        delivery_multiplier = random.uniform(1.3, 1.6)
    else:
        delivery_multiplier = random.uniform(1.0, 1.2)
    
    base_times = [12, 15, 10, 8, 9, 18, 14]
    shops["Delivery Time"] = [int(t * delivery_multiplier) for t in base_times]
    
    # Generate dynamic ratings (slight variation)
    shops["Current Rating"] = shops["Trust Rating"].apply(
        lambda x: round(x + random.uniform(-0.1, 0.1), 1)
    )
    
    return shops

@st.cache_data(ttl=60)
def get_live_prices():
    """Generate live prices with random variations"""
    base_prices = {
        "K001": {"Rice (₹/kg)": 52, "Milk (₹/L)": 27, "Eggs (₹/dozen)": 60, "Bread (₹/pack)": 35,
                "Sugar (₹/kg)": 42, "Oil (₹/L)": 190, "Potatoes (₹/kg)": 25, "Onions (₹/kg)": 30},
        "K002": {"Rice (₹/kg)": 55, "Milk (₹/L)": 28, "Eggs (₹/dozen)": 62, "Bread (₹/pack)": 38,
                "Sugar (₹/kg)": 44, "Oil (₹/L)": 195, "Potatoes (₹/kg)": 26, "Onions (₹/kg)": 32},
        "K003": {"Rice (₹/kg)": 54, "Milk (₹/L)": 26, "Eggs (₹/dozen)": 58, "Bread (₹/pack)": 34,
                "Sugar (₹/kg)": 41, "Oil (₹/L)": 185, "Potatoes (₹/kg)": 24, "Onions (₹/kg)": 28},
        "W001": {"Rice (₹/kg)": 62, "Milk (₹/L)": 34, "Eggs (₹/dozen)": 70, "Bread (₹/pack)": 45,
                "Sugar (₹/kg)": 50, "Oil (₹/L)": 210, "Potatoes (₹/kg)": 30, "Onions (₹/kg)": 35},
        "W002": {"Rice (₹/kg)": 60, "Milk (₹/L)": 32, "Eggs (₹/dozen)": 68, "Bread (₹/pack)": 42,
                "Sugar (₹/kg)": 48, "Oil (₹/L)": 205, "Potatoes (₹/kg)": 29, "Onions (₹/kg)": 34},
        "K004": {"Rice (₹/kg)": 53, "Milk (₹/L)": 28, "Eggs (₹/dozen)": 61, "Bread (₹/pack)": 36,
                "Sugar (₹/kg)": 43, "Oil (₹/L)": 192, "Potatoes (₹/kg)": 26, "Onions (₹/kg)": 31},
        "K005": {"Rice (₹/kg)": 56, "Milk (₹/L)": 29, "Eggs (₹/dozen)": 63, "Bread (₹/pack)": 39,
                "Sugar (₹/kg)": 45, "Oil (₹/L)": 198, "Potatoes (₹/kg)": 27, "Onions (₹/kg)": 33}
    }
    
    # Add 5% variation
    live_prices = {}
    for shop_id, products in base_prices.items():
        live_prices[shop_id] = {
            product: round(price * (1 + random.uniform(-0.05, 0.05)), 1)
            for product, price in products.items()
        }
    
    return live_prices

def calculate_smart_score(row, product, weights, support_local):
    """Calculate dynamic smart score"""
    # Get max values for normalization
    max_price = row[product].max() if hasattr(row[product], 'max') else row[product]
    max_delivery = row['Delivery Time'].max() if hasattr(row['Delivery Time'], 'max') else row['Delivery Time']
    
    # Calculate individual scores (0-100)
    price_score = 100 * (max_price - row[product]) / max_price if max_price > 0 else 50
    
    delivery_score = 100 * (60 - row['Delivery Time']) / 60 if row['Delivery Time'] <= 60 else 0
    
    trust_score = row['Current Rating'] * 20  # Convert 5-star to 0-100
    
    fee_score = 100 * (50 - row['Delivery Fee']) / 50 if row['Delivery Fee'] <= 50 else 0
    
    availability_score = 100 if row['Open 24x7'] else 70
    
    # Apply weights
    total_score = (
        price_score * weights['price'] +
        delivery_score * weights['delivery'] +
        trust_score * weights['trust'] +
        fee_score * weights['fee'] +
        availability_score * weights['availability']
    )
    
    # Apply local business boost
    if support_local and row['Type'] == 'Kirana':
        total_score *= 1.1
    
    return round(total_score, 1)

def open_google_maps(lat, lon, shop_name):
    """Open Google Maps with directions"""
    google_maps_url = f"https://www.google.com/maps/dir/?api=1&destination={lat},{lon}&travelmode=driving"
    
    # Create a markdown link that opens in new tab
    map_html = f"""
    <a href="{google_maps_url}" target="_blank">
        <button style='
            background-color: #4CAF50;
            color: white;
            padding: 10px 20px;
            border: none;
            border-radius: 5px;
            cursor: pointer;
            font-size: 16px;
        '>
            🗺️ Open Google Maps for {shop_name}
        </button>
    </a>
    """
    return map_html

def get_dynamic_contact_info(shop_id, shop_type):
    """Generate dynamic contact information"""
    # Base numbers
    if shop_type == "Kirana":
        base_number = "98765432"
        last_two = random.randint(10, 99)
        phone = f"+91 {base_number}{last_two}"
        whatsapp = f"+91 {base_number}{last_two}"
    else:
        # Warehouse numbers (toll-free)
        base_number = "1800"
        middle = random.choice(["123", "456", "789", "987"])
        last_four = random.randint(1000, 9999)
        phone = f"{base_number} {middle} {last_four}"
        whatsapp = "Not Available"
    
    return phone, whatsapp

# ==================== SESSION STATE ====================
if 'comparison_history' not in st.session_state:
    st.session_state.comparison_history = []

if 'selected_shop' not in st.session_state:
    st.session_state.selected_shop = None

# ==================== HEADER ====================
st.markdown("<h1 style='text-align: center; color: #FF6B35;'>🛒 KiranaSmart Pro</h1>", unsafe_allow_html=True)
st.markdown("<h3 style='text-align: center; color: #2E86AB;'>AI-Powered Hyperlocal Grocery Intelligence</h3>", unsafe_allow_html=True)

# Stats row
col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Active Shops", "12,847", "+234")
with col2:
    st.metric("Avg Savings", "₹127", "18%")
with col3:
    st.metric("Local Kiranas", "9,423", "73%")
with col4:
    st.metric("Customer Rating", "4.8/5", "⭐")

st.markdown("---")

# ==================== SIDEBAR ====================
with st.sidebar:
    st.markdown("### ⚙️ Smart Configuration")
    
    # User preferences
    user_type = st.selectbox("👤 Shopping For", ["Individual", "Family (4+)", "Business"])
    priority = st.multiselect(
        "🎯 Priority Factors",
        ["Lowest Price", "Fastest Delivery", "Highest Quality", "Support Local", "24/7 Available"],
        default=["Lowest Price", "Fastest Delivery"]
    )
    
    # Advanced filters
    with st.expander("🔍 Advanced Filters"):
        delivery_range = st.slider("Max Delivery Time (mins)", 10, 120, 45)
        min_rating = st.slider("Min Trust Rating", 3.0, 5.0, 4.0, 0.1)
        max_fee = st.slider("Max Delivery Fee (₹)", 0, 100, 50)
        show_24x7 = st.checkbox("24/7 Open Only")
        support_local = st.checkbox("💝 Prioritize Local Kiranas", True)
    
    # Scoring weights
    with st.expander("📊 Scoring Weights"):
        price_weight = st.slider("Price", 0.0, 1.0, 0.4, 0.05)
        delivery_weight = st.slider("Delivery", 0.0, 1.0, 0.3, 0.05)
        trust_weight = st.slider("Trust", 0.0, 1.0, 0.2, 0.05)
        fee_weight = st.slider("Fee", 0.0, 1.0, 0.1, 0.05)
    
    weights = {
        'price': price_weight,
        'delivery': delivery_weight,
        'trust': trust_weight,
        'fee': fee_weight,
        'availability': 0.1
    }
    
    # Quick actions
    st.markdown("---")
    st.markdown("### 📱 Quick Actions")
    if st.button("🔄 Refresh Live Data"):
        st.cache_data.clear()
        st.rerun()

# ==================== MAIN INTERFACE ====================
tab1, tab2, tab3, tab4 = st.tabs(["🔍 Smart Compare", "📈 Analytics", "🗺️ Live Map", "🏆 Features"])

with tab1:
    # Product selection
    col_a, col_b, col_c = st.columns([2, 1, 1])
    
    with col_a:
        product = st.selectbox(
            "🧺 Select Product",
            ["Rice (₹/kg)", "Milk (₹/L)", "Eggs (₹/dozen)", "Bread (₹/pack)", 
             "Sugar (₹/kg)", "Oil (₹/L)", "Potatoes (₹/kg)", "Onions (₹/kg)"],
            key="product"
        )
    
    with col_b:
        quantity = st.number_input("Quantity", min_value=1, max_value=100, value=1)
    
    with col_c:
        budget = st.number_input("💰 Max Budget", min_value=50, max_value=5000, value=500, step=50)
    
    # Load data
    shops_df = load_shops_data()
    prices_dict = get_live_prices()
    
    # Merge prices into shops dataframe
    prices_df = pd.DataFrame(prices_dict).T.reset_index().rename(columns={'index': 'Shop ID'})
    df = pd.merge(shops_df, prices_df, on='Shop ID')
    
    # Apply filters
    mask = (
        (df[product] * quantity <= budget) &
        (df['Delivery Time'] <= delivery_range) &
        (df['Current Rating'] >= min_rating) &
        (df['Delivery Fee'] <= max_fee)
    )
    
    if show_24x7:
        mask = mask & df['Open 24x7']
    
    df_filtered = df[mask].copy()
    
    if not df_filtered.empty:
        # Calculate smart scores
        df_filtered['Smart Score'] = df_filtered.apply(
            lambda row: calculate_smart_score(row, product, weights, support_local), axis=1
        )
        
        df_filtered = df_filtered.sort_values('Smart Score', ascending=False)
        
        # Save to history
        best_shop = df_filtered.iloc[0]
        st.session_state.comparison_history.append({
            'timestamp': datetime.now().strftime("%H:%M"),
            'product': product,
            'best_shop': best_shop['Shop Name'],
            'price': best_shop[product],
            'score': best_shop['Smart Score']
        })
        
        # Display top recommendations
        st.markdown("### 🏆 Top Recommendations")
        
        cols = st.columns(min(3, len(df_filtered)))
        for idx, (_, row) in enumerate(df_filtered.head(3).iterrows()):
            with cols[idx]:
                with st.container(border=True):
                    shop_type = "🛍️" if row['Type'] == 'Kirana' else "🏭"
                    st.markdown(f"#### {shop_type} {row['Shop Name']}")
                    
                    col_price, col_time = st.columns(2)
                    with col_price:
                        st.metric("Price", f"₹{row[product]}", f"Total: ₹{row[product] * quantity}")
                    with col_time:
                        st.metric("Delivery", f"{row['Delivery Time']} min", f"₹{row['Delivery Fee']} fee")
                    
                    st.progress(row['Smart Score']/100, f"Score: {row['Smart Score']}")
                    
                    # Contact info
                    with st.expander("📞 Contact Info"):
                        st.write(f"**Phone:** {row['Phone']}")
                        st.write(f"**WhatsApp:** {row['WhatsApp']}")
                        st.write(f"**Address:** {row['Address']}")
                    
                    # Action buttons
                    col_btn1, col_btn2 = st.columns(2)
                    with col_btn1:
                        if st.button(f"📞 Call", key=f"call_{idx}"):
                            st.session_state.selected_shop = row['Shop ID']
                            st.success(f"📱 Calling {row['Phone']}...")
                    
                    with col_btn2:
                        if st.button(f"🗺️ Directions", key=f"dir_{idx}"):
                            map_html = open_google_maps(row['Latitude'], row['Longitude'], row['Shop Name'])
                            st.markdown(map_html, unsafe_allow_html=True)
        
        # Detailed comparison table
        st.markdown("### 📊 Detailed Comparison")
        display_cols = ['Shop Name', 'Type', product, 'Delivery Time', 
                       'Delivery Fee', 'Current Rating', 'Smart Score', 'Phone']
        
        st.dataframe(
            df_filtered[display_cols]
            .style.background_gradient(subset=['Smart Score'], cmap='RdYlGn'),
            use_container_width=True,
            height=250
        )
        
        # Best choice highlight
        st.success(f"""
        🎯 **Optimal Choice:** **{best_shop['Shop Name']}**
        
        • 💰 **Price:** ₹{best_shop[product]} per unit
        • 🚴 **Delivery:** {best_shop['Delivery Time']} minutes
        • ⭐ **Trust:** {best_shop['Current Rating']}/5
        • 📊 **Smart Score:** {best_shop['Smart Score']}
        • 📞 **Contact:** {best_shop['Phone']}
        
        **Total Cost:** ₹{best_shop[product] * quantity} | **Savings:** ₹{(df[product].max() - best_shop[product]) * quantity:.0f}
        """)
        
        # Map button for best shop
        st.markdown("### 🗺️ Get Directions to Best Shop")
        col_map1, col_map2, col_map3 = st.columns(3)
        
        with col_map1:
            map_html = open_google_maps(best_shop['Latitude'], best_shop['Longitude'], best_shop['Shop Name'])
            st.markdown(map_html, unsafe_allow_html=True)
        
        with col_map2:
            if st.button("📞 Call Best Shop", type="primary", use_container_width=True):
                st.info(f"📱 Dialing: {best_shop['Phone']}")
                # Simulate call
                st.balloons()
        
        with col_map3:
            if st.button("💬 WhatsApp Order", use_container_width=True):
                if best_shop['WhatsApp'] != "Not Available":
                    st.success(f"Opening WhatsApp for {best_shop['Shop Name']}")
                else:
                    st.warning("WhatsApp not available for this shop")
    
    else:
        st.warning("🚫 No shops match your criteria. Try adjusting filters.")
        
        # Show alternatives
        st.markdown("### 🎯 Nearest Alternatives")
        alt_df = df.nsmallest(3, 'Delivery Time')[['Shop Name', product, 'Delivery Time', 'Current Rating', 'Phone']]
        st.dataframe(alt_df, use_container_width=True)

with tab2:
    st.markdown("## 📈 Market Intelligence Dashboard")
    
    # Load data
    df = pd.merge(load_shops_data(), pd.DataFrame(get_live_prices()).T, 
                  left_on='Shop ID', right_index=True)
    
    # Price comparison chart
    st.markdown("### 💰 Price Comparison Across Shop Types")
    
    price_products = ['Rice (₹/kg)', 'Milk (₹/L)', 'Eggs (₹/dozen)', 'Bread (₹/pack)']
    melted_df = df.melt(id_vars=['Type', 'Shop Name'], 
                        value_vars=price_products,
                        var_name='Product', value_name='Price')
    
    fig = px.box(
        melted_df,
        x='Type',
        y='Price',
        color='Type',
        points='all',
        title='Price Distribution: Kirana vs Warehouse'
    )
    st.plotly_chart(fig, use_container_width=True)
    
    # KPIs
    st.markdown("### 📊 Performance Metrics")
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        kirana_avg = df[df['Type'] == 'Kirana']['Rice (₹/kg)'].mean()
        warehouse_avg = df[df['Type'] == 'Warehouse']['Rice (₹/kg)'].mean()
        savings_pct = ((warehouse_avg - kirana_avg) / warehouse_avg) * 100
        st.metric("Avg Kirana Savings", f"{savings_pct:.1f}%", "vs Warehouses")
    
    with col2:
        avg_rating_kirana = df[df['Type'] == 'Kirana']['Current Rating'].mean()
        avg_rating_warehouse = df[df['Type'] == 'Warehouse']['Current Rating'].mean()
        st.metric("Trust Advantage", f"{avg_rating_kirana:.1f}", f"vs {avg_rating_warehouse:.1f}")
    
    with col3:
        avg_delivery_kirana = df[df['Type'] == 'Kirana']['Delivery Time'].mean()
        avg_delivery_warehouse = df[df['Type'] == 'Warehouse']['Delivery Time'].mean()
        st.metric("Delivery Speed", f"{avg_delivery_kirana:.0f} min", f"vs {avg_delivery_warehouse:.0f} min")
    
    with col4:
        total_shops = len(df)
        kirana_shops = len(df[df['Type'] == 'Kirana'])
        st.metric("Local Coverage", f"{kirana_shops} shops", f"{int(kirana_shops/total_shops*100)}% of total")
    
    # History chart
    if st.session_state.comparison_history:
        st.markdown("### 📈 Your Comparison History")
        history_df = pd.DataFrame(st.session_state.comparison_history)
        
        fig2 = px.line(
            history_df.tail(10),
            x='timestamp',
            y='score',
            title='Smart Scores Over Time',
            markers=True,
            line_shape='spline'
        )
        fig2.update_layout(yaxis_title="Smart Score", xaxis_title="Time")
        st.plotly_chart(fig2, use_container_width=True)
    
    # Shop performance
    st.markdown("### 🏆 Shop Performance Ranking")
    performance_df = df[['Shop Name', 'Type', 'Current Rating', 'Delivery Time', 'Rice (₹/kg)']].copy()
    performance_df['Performance Score'] = (
        (5 - performance_df['Current Rating']) * 20 +
        performance_df['Delivery Time'] +
        performance_df['Rice (₹/kg)'] / 10
    )
    performance_df = performance_df.sort_values('Performance Score')
    
    st.dataframe(
        performance_df.style.background_gradient(subset=['Current Rating'], cmap='YlOrRd'),
        use_container_width=True
    )

with tab3:
    st.markdown("## 🗺️ Interactive Shop Map")
    
    # Load data
    df = load_shops_data()
    
    # Create interactive map
    fig = px.scatter_mapbox(
        df,
        lat="Latitude",
        lon="Longitude",
        hover_name="Shop Name",
        hover_data=["Address", "Current Rating", "Delivery Time", "Phone", "Open 24x7"],
        color="Type",
        size="Current Rating",
        zoom=11,
        height=500,
        title="📍 Live Shop Locations in Hyderabad",
        color_discrete_map={"Kirana": "#2E86AB", "Warehouse": "#FF6B35"}
    )
    
    fig.update_layout(
        mapbox_style="open-street-map",
        margin={"r": 0, "t": 30, "l": 0, "b": 0}
    )
    
    st.plotly_chart(fig, use_container_width=True)
    
    # Shop directory with quick actions
    st.markdown("### 📋 Shop Directory")
    
    for idx, row in df.iterrows():
        with st.expander(f"{'🛍️' if row['Type'] == 'Kirana' else '🏭'} {row['Shop Name']}"):
            col_dir1, col_dir2, col_dir3 = st.columns([2, 1, 1])
            
            with col_dir1:
                st.write(f"**Address:** {row['Address']}")
                st.write(f"**Rating:** ⭐ {row['Current Rating']}/5")
                st.write(f"**Delivery Time:** {row['Delivery Time']} mins")
                st.write(f"**24/7:** {'✅ Yes' if row['Open 24x7'] else '❌ No'}")
            
            with col_dir2:
                st.write(f"**Phone:**")
                st.code(row['Phone'], language=None)
                if st.button(f"Call", key=f"map_call_{idx}"):
                    st.success(f"Calling {row['Phone']}...")
            
            with col_dir3:
                st.write("**Get Directions:**")
                if st.button(f"🗺️ Map", key=f"map_dir_{idx}"):
                    map_html = open_google_maps(row['Latitude'], row['Longitude'], row['Shop Name'])
                    st.markdown(map_html, unsafe_allow_html=True)
    
    # Quick search
    st.markdown("### 🔍 Find Nearest Shops")
    user_location = st.text_input("Enter your location (e.g., Hitech City, Hyderabad):", "Hitech City")
    
    if user_location:
        # Simulate distance calculation
        st.info(f"Finding shops near {user_location}...")
        nearby_shops = df.nsmallest(5, 'Delivery Time')[['Shop Name', 'Delivery Time', 'Current Rating', 'Phone']]
        st.dataframe(nearby_shops, use_container_width=True)


    
    # Demo video placeholder
    st.markdown("### 🎥 Live Demo Features")
    col_demo1, col_demo2, col_demo3 = st.columns(3)
    
    with col_demo1:
        st.info("""
        **📞 Contact System**
        - Dynamic phone numbers
        - WhatsApp integration
        - One-click calling
        """)
    
    with col_demo2:
        st.info("""
        **🗺️ Maps Integration**
        - Google Maps links
        - Get directions
        - Live locations
        """)
    
    with col_demo3:
        st.info("""
        **📊 Live Analytics**
        - Price trends
        - Shop rankings
        - Savings calculator
        """)

# ==================== FOOTER ====================
st.markdown("---")
st.markdown("""
<div style='text-align: center'>
    <p><strong>© 2024 KiranaSmart Pro | Made with ❤️ for India's Local Businesses</strong></p>
    <p><small>🔄 Real-time data | 📱 Contact integration | 🗺️ Live maps | v2.2.0</small></p>
    <p><small>Data updates every 5 minutes | All contact numbers are simulated for demo</small></p>
</div>
""", unsafe_allow_html=True)

# ==================== CONTACT MODAL ====================
if st.session_state.get('selected_shop'):
    shop_info = df[df['Shop ID'] == st.session_state.selected_shop].iloc[0]
    
    # Create a modal-like expander
    with st.expander("📞 Active Call", expanded=True):
        st.markdown(f"### Calling: {shop_info['Shop Name']}")
        st.markdown(f"**Phone Number:** `{shop_info['Phone']}`")
        
        col_call1, col_call2, col_call3 = st.columns(3)
        with col_call1:
            if st.button("📞 Connect Call", type="primary"):
                st.balloons()
                st.success(f"Connected to {shop_info['Shop Name']}!")
        with col_call2:
            if st.button("📱 Switch to WhatsApp"):
                if shop_info['WhatsApp'] != "Not Available":
                    st.info(f"Opening WhatsApp: {shop_info['WhatsApp']}")
                else:
                    st.warning("WhatsApp not available for this shop")
        with col_call3:
            if st.button("❌ End Call"):
                st.session_state.selected_shop = None
                st.rerun()