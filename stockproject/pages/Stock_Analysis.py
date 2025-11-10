
import streamlit as st
import pandas as pd
import yfinance as yf
import plotly.graph_objects as go
import datetime
import ta
from pages.utils.plotly_figure import MACD, RSI, Moving_average, candlestick, close_chart, plotly_table



#setting page config 
st.set_page_config(
    page_title = "Stock Analysis",
    page_icon = "page_with_curl",
    layout ="wide"
)

st.title("Stock Analysis")

col1, col2, col3 = st.columns(3)

today = datetime.date.today()

with col1:
    ticker = st.text_input("Stock Ticker","TSLA")
with col2:
    start_date = st.date_input("Choose Start Date",datetime.date(today.year -1,today.month,today.day))
with col3:
    end_date = st.date_input("Choose End Date",datetime.date(today.year,today.month,today.day))

st.subheader(ticker)

stock = yf.Ticker(ticker)
info= stock.info

st.write("*Business Summary:*", info.get('longBusinessSummary', 'Summary not available'))
st.write("*Sector:*", info.get('sector', 'N/A'))
st.write("*Industry:*", info.get('industry', 'N/A'))
st.write("*Full Time Employees:*", info.get('fullTimeEmployees', 'N/A'))
st.write("*Website:*", info.get('website', 'N/A'))

col1, col2 = st.columns(2)

with col1:
    df = pd.DataFrame(index=['Market Cap', 'Beta', 'EPS', 'PE Ratio'])
    df[''] = [stock.info["marketCap"], stock.info["beta"],stock.info["trailingEps"], stock.info["trailingPE"]]
    fig_df = plotly_table(df)
    st.plotly_chart(fig_df,use_container_width =True)

with col2:
    df = pd.DataFrame(index=['Quick Ratio', 'Revenue per share', 'Profit Margins', 'Debt to Equity','Return on Equity'])
    df['1'] = [stock.info["quickRatio"], stock.info["revenuePerShare"], stock.info["profitMargins"], stock.info["debtToEquity"], stock.info["returnOnEquity"]]
    fig_df = plotly_table(df)
    st.plotly_chart(fig_df,use_container_width =True)

data = yf.download(ticker,start=start_date,end= end_date)

col1,col2,col3 = st.columns(3)
daily_change = data['Close'].iloc[-1]-data['Close'].iloc[-2]
col1.metric("Daily Change", str(round(data['Close'].iloc[-1],2)), str(round(daily_change,2)))

last_10_df = data.tail(10).sort_index(ascending =False).round(3)
fig_df = plotly_table(last_10_df) 

st.write('#### Historical Data (Last 10 days)')
st.plotly_chart(fig_df,use_container_width =True)

col1, col2, col3, col4, col5, col6, col7, col8, col9, col10, col11, col12 = st.columns([1,1,1,1,1,1,1,1,1,1,1,1])

num_period = ''

with col1:
    if st.button('5D'):
        num_period = '5d'

with col2:
    if st.button('1M'):
        num_period = '1mo'

with col3:
    if st.button('6M'):
        num_period = '6mo'

with col4:
    if st.button('YD'):
        num_period = 'ytd'

with col5:
    if st.button('1Y'):
        num_period = '1y'

with col6:
    if st.button('5Y'):
        num_period = '5y'

with col7:
    if st.button('MX'):
        num_period = 'max'

import streamlit as st

# Define columns: col1 and col2 get a width of 1, and col3 gets a width of 4.
col1, col2, col3 = st.columns((1, 1, 4))

with col1:
    # Select box for choosing the chart type
    chart_type = st.selectbox('', ('Candle', 'Line'))

with col2:
    # If the user selects 'Candle' chart type
    if chart_type == 'Candle':
        # Offer a limited set of indicators (RSI and MACD)
        indicators = st.selectbox('', ('RSI', 'MACD'))
    # Otherwise (if 'Line' is selected)
    else:
        # Offer a broader set of indicators including 'Moving Average'
        indicators = st.selectbox('', ('RSI', 'Moving Average', 'MACD'))

ticker_ = yf.Ticker(ticker)

# These lines appear redundant in the image, fetching 'max' history twice.
# I'll include both as shown in the picture.
new_df1 = ticker_.history(period = 'max') 
data1 = ticker_.history(period = 'max') 

# Conditional logic for plotting based on user selections
if num_period == '':
    
    # 1. Candle Chart with RSI Indicator
    if chart_type == 'Candle' and indicators == 'RSI':
        st.plotly_chart(candlestick(data1, '1y'), use_container_width=True)
        st.plotly_chart(RSI(data1, '1y'), use_container_width=True)

    # 2. Candle Chart with MACD Indicator
    if chart_type == 'Candle' and indicators == 'MACD':
        st.plotly_chart(candlestick(data1, '1y'), use_container_width=True)
        st.plotly_chart(MACD(data1, '1y'), use_container_width=True)

    # 3. Line Chart (Close Price) with RSI Indicator
    if chart_type == 'Line' and indicators == 'RSI':
        st.plotly_chart(close_chart(data1, '1y'), use_container_width=True)
        st.plotly_chart(RSI(data1, '1y'), use_container_width=True)

    # 4. Line Chart with Moving Average (This block is cut off)
    if chart_type == 'Line' and indicators == 'Moving Average':
        st.plotly_chart(Moving_average(data1, '1y'), use_container_width=True)
        # The line below is a common way to complete this chart type, but is inferred.
        # st.plotly_chart(close_chart(data1, '1y'), use_container_width=True)
    if chart_type == 'Line' and indicators == 'MACD':
        st.plotly_chart(close_chart(data1,'1y'),use_container_width = True)
        st.plotly_chart(MACD(data1,'1y'),use_container_width = True)

else:
    # 1. Candle Chart with RSI Indicator
    if chart_type == 'Candle' and indicators == 'RSI':
        st.plotly_chart(candlestick(new_df1, num_period), use_container_width=True)
        st.plotly_chart(RSI(new_df1, num_period), use_container_width=True)

    # 2. Candle Chart with MACD Indicator
    if chart_type == 'Candle' and indicators == 'MACD':
        st.plotly_chart(candlestick(new_df1, num_period), use_container_width=True)
        st.plotly_chart(MACD(new_df1, num_period), use_container_width=True)

    # 3. Line Chart (Close Price) with RSI Indicator
    if chart_type == 'Line' and indicators == 'RSI':
        st.plotly_chart(close_chart(new_df1, num_period), use_container_width=True)
        st.plotly_chart(RSI(new_df1, num_period), use_container_width=True)

    # 4. Line Chart with Moving Average
    if chart_type == 'Line' and indicators == 'Moving Average':
        st.plotly_chart(Moving_average(new_df1, num_period), use_container_width=True)

    # 5. Line Chart (Close Price) with MACD Indicator
    if chart_type == 'Line' and indicators == 'MACD':
        st.plotly_chart(close_chart(new_df1, num_period), use_container_width=True)
        st.plotly_chart(MACD(new_df1, num_period), use_container_width=True)