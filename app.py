import streamlit as st
import requests
import pandas as pd
from datetime import datetime
import time

# Page configuration
st.set_page_config(
    page_title="Crypto Tracker",
    page_icon="💰",
    layout="wide"
)

# App title
st.title("💰 Real-Time Crypto Tracker")
st.markdown("Live cryptocurrency prices from Binance")

# Default coins to track
DEFAULT_COINS = ["BTCUSDT", "ETHUSDT", "XRPUSDT", "ICPUSDT", "SOLUSDT", "BNBUSDT"]

def get_crypto_data(symbol):
    """
    Fetch live cryptocurrency data from Binance public API
    Returns a dictionary with price information
    """
    try:
        url = f"https://api.binance.com/api/v3/ticker/24hr?symbol={symbol}"
        response = requests.get(url, timeout=5)
        response.raise_for_status()
        data = response.json()
        
        return {
            "Symbol": symbol.replace("USDT", ""),
            "Last Price": f"${float(data['lastPrice']):,.2f}",
            "24h Change": f"{float(data['priceChangePercent']):.2f}%",
            "24h High": f"${float(data['highPrice']):,.2f}",
            "24h Low": f"${float(data['lowPrice']):,.2f}",
            "Quote Volume": f"${float(data['quoteVolume']):,.0f}",
            "change_value": float(data['priceChangePercent'])  # For coloring
        }
    except Exception as e:
        st.error(f"Error fetching data for {symbol}: {str(e)}")
        return None

def color_change(val):
    """
    Color code the 24h Change column
    Green for positive, red for negative
    """
    try:
        # Extract the numeric value
        num = float(val.replace('%', ''))
        color = 'green' if num >= 0 else 'red'
        return f'color: {color}; font-weight: bold'
    except:
        return ''

# Create placeholder for the data table
data_placeholder = st.empty()

# Create placeholder for last update time
time_placeholder = st.empty()

# Auto-refresh section
st.sidebar.header("⚙️ Settings")
st.sidebar.markdown("**Auto-refresh:** Every 60 seconds")
st.sidebar.markdown("---")
st.sidebar.info("This app pulls live data from the Binance public API. No API keys required!")

# Main loop for auto-refresh
refresh_counter = 0

while True:
    # Fetch data for all coins
    crypto_data = []
    
    with st.spinner('Fetching live prices...'):
        for coin in DEFAULT_COINS:
            data = get_crypto_data(coin)
            if data:
                crypto_data.append(data)
    
    if crypto_data:
        # Create DataFrame
        df = pd.DataFrame(crypto_data)
        
        # Drop the helper column before display
        display_df = df.drop(columns=['change_value'])
        
        # Style the dataframe
        styled_df = display_df.style.applymap(
            color_change, 
            subset=['24h Change']
        ).set_properties(**{
            'text-align': 'center',
            'font-size': '14px'
        }).set_table_styles([
            {'selector': 'th', 'props': [('text-align', 'center'), ('font-weight', 'bold'), ('background-color', '#f0f2f6')]}
        ])
        
        # Display the styled dataframe
        data_placeholder.dataframe(styled_df, use_container_width=True, hide_index=True)
        
        # Show metrics in columns
        st.markdown("### 📊 Quick Stats")
        cols = st.columns(len(DEFAULT_COINS))
        
        for idx, (col, data) in enumerate(zip(cols, crypto_data)):
            with col:
                change_val = data['change_value']
                delta_color = "normal" if change_val >= 0 else "inverse"
                st.metric(
                    label=data['Symbol'],
                    value=data['Last Price'],
                    delta=data['24h Change'],
                    delta_color=delta_color
                )
    
    # Update last refresh time
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    time_placeholder.markdown(f"**Last updated:** {current_time}")
    
    # Wait 60 seconds before next refresh
    refresh_counter += 1
    time.sleep(60)
