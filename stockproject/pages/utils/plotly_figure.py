import plotly.graph_objects as go
import dateutil
import pandas_ta as pta
import datetime


def plotly_table(dataframe):
    """
    Creates a Plotly table figure from a pandas DataFrame.
    """
    headerColor = 'grey'
    rowEvenColor = '#f8fafd'
    rowOddColor = '#E1EFFF'

    # Create the base figure with a Plotly Table (go.Table)
    fig = go.Figure(data=[go.Table(
        
        # Header definition
        header=dict(
            # Formats column names with bold tags for Plotly display
            values=["<b>"+str(i)[:10]+"</b>" for i in dataframe.columns],
            line_color='#0078ff', 
            fill_color='#0078ff', 
            align='center', 
            font=dict(color='white', size=15), 
            height=35
        ),
        
        # Cells definition (data rows)
        cells=dict(
            # Formats index and data with bold tags for Plotly display
            values=[["<b>"+str(i)+"</b>" for i in dataframe.index]] + [dataframe[i] for i in dataframe.columns], 
            fill_color=[[rowOddColor, rowEvenColor]*len(dataframe.index)], 
            align='left', 
            line_color='white', 
            font=dict(color='black', size=15)
        )
    )])

    # Update layout for size and margins
    fig.update_layout(height=400, margin=dict(l=0, r=0, t=0, b=0))

    return fig

def filter_data(dataframe, num_period):
    if num_period == '1mo':
        # 1 month ago from the last date in the index
        date = dataframe.index[-1] + dateutil.relativedelta.relativedelta(months=-1)
    elif num_period == '5d':
        # 5 days ago from the last date in the index
        date = dataframe.index[-1] + dateutil.relativedelta.relativedelta(days=-5)
    elif num_period == '6mo':
        # 6 months ago from the last date in the index
        date = dataframe.index[-1] + dateutil.relativedelta.relativedelta(months=-6)
    elif num_period == '1y':
        # 1 year ago from the last date in the index
        date = dataframe.index[-1] + dateutil.relativedelta.relativedelta(years=-1)
    elif num_period == '5y':
        # 5 years ago from the last date in the index
        date = dataframe.index[-1] + dateutil.relativedelta.relativedelta(years=-5)
    elif num_period == 'ytd':
        # Start of the year of the last date in the index
        date = datetime.datetime(dataframe.index[-1].year, 1, 1).strftime('%Y-%m-%d')
    else:
        # Default to the very first date in the index (MAX period)
        date = dataframe.index[0]

    return dataframe.reset_index()[dataframe.reset_index()['Date'] > date]

def close_chart(dataframe, num_period=False):
    if num_period:
        # Filter the DataFrame using the custom function from a previous step
        dataframe = filter_data(dataframe, num_period)

    # Initialize a Plotly figure object
    fig = go.Figure()

    # 1. Open Price Line
    fig.add_trace(go.Scatter(
        x=dataframe['Date'], 
        y=dataframe['Open'], 
        mode='lines', 
        name='Open', 
        line=dict(width=2, color='#5ab7ff')
    ))

    # 2. Close Price Line
    fig.add_trace(go.Scatter(
        x=dataframe['Date'], 
        y=dataframe['Close'], 
        mode='lines', 
        name='Close', 
        line=dict(width=2, color='black')
    ))

    # 3. High Price Line
    fig.add_trace(go.Scatter(
        x=dataframe['Date'], 
        y=dataframe['High'], 
        mode='lines', 
        name='High', 
        line=dict(width=2, color='#0078ff')
    ))

    # 4. Low Price Line
    fig.add_trace(go.Scatter(
        x=dataframe['Date'], 
        y=dataframe['Low'], 
        mode='lines', 
        name='Low', 
        line=dict(width=2, color='red')
    ))
    
    # Update layout settings
    fig.update_xaxes(rangeslider_visible=True)
    fig.update_layout(
        height=500, 
        margin=dict(l=0, r=0, t=20, b=0), 
        plot_bgcolor='white', 
        paper_bgcolor='#e1efff', 
        legend=dict(
            yanchor="top",
            xanchor="right"
        )
    )

    return fig

def candlestick(dataframe, num_period):
    # Filter the DataFrame based on the selected time period
    dataframe = filter_data(dataframe, num_period)

    fig = go.Figure()
    
    # Add the Candlestick trace
    fig.add_trace(go.Candlestick(
        x=dataframe['Date'],
        open=dataframe['Open'], 
        high=dataframe['High'],
        low=dataframe['Low'], 
        close=dataframe['Close']
    ))
    
    # Update layout settings
    fig.update_layout(
        showlegend=False, 
        height=500,
        margin=dict(l=0, r=20, t=20, b=0), 
        plot_bgcolor='white', 
        paper_bgcolor='#e1efff'
    )
    return fig

def RSI(dataframe, num_period):
    # Calculate the RSI (assumes 'pandas_ta' is imported as 'pta')
    dataframe['RSI'] = pta.rsi(dataframe['Close']) 
    
    # Filter the DataFrame based on the selected time period
    dataframe = filter_data(dataframe, num_period)

    fig = go.Figure()

    # 1. RSI Line Plot
    fig.add_trace(go.Scatter(
        x=dataframe['Date'],
        y=dataframe['RSI'], 
        name='RSI', 
        marker_color='orange', 
        line=dict(width=2, color='orange'),
    ))

    # 2. Overbought Threshold (70)
    fig.add_trace(go.Scatter(
        x=dataframe['Date'],
        y=[70] * len(dataframe), 
        name='Overbought', 
        marker_color='red', 
        line=dict(width=2, color='red', dash='dash'),
    ))

    # 3. Oversold Threshold (30)
    fig.add_trace(go.Scatter(
        x=dataframe['Date'],
        y=[30] * len(dataframe), 
        fill='tonexty', # Fills the area between this line (30) and the previous trace (70)
        name='Oversold', 
        marker_color='#79da84', 
        line=dict(width=2, color='#79da84', dash='dash')
    ))

    # Update layout settings
    fig.update_layout(
        yaxis_range=[0, 100],
        height=200, 
        plot_bgcolor='white', 
        paper_bgcolor='#e1efff',
        margin=dict(l=0, r=0, t=0, b=0), 
        legend=dict(
            orientation="h",
            yanchor="top",
            y=1.02,
            xanchor="right",
            x=1
        )
    )

    return fig

def Moving_average(dataframe, num_period):
    # Calculate the 50-period Simple Moving Average (SMA) 
    # (Assumes 'pandas_ta' is imported as 'pta')
    dataframe['SMA_50'] = pta.sma(dataframe['Close'], 50)
    
    # Filter the DataFrame based on the selected time period
    dataframe = filter_data(dataframe, num_period)
    
    # Initialize a Plotly figure object
    fig = go.Figure()
    
    # 1. Open Price Line
    fig.add_trace(go.Scatter(
        x=dataframe['Date'], 
        y=dataframe['Open'], 
        mode='lines', 
        name='Open', 
        line=dict(width=2, color='#5ab7ff')
    ))
    
    # 2. Close Price Line
    fig.add_trace(go.Scatter(
        x=dataframe['Date'], 
        y=dataframe['Close'], 
        mode='lines', 
        name='Close', 
        line=dict(width=2, color='black')
    ))
    
    # 3. High Price Line
    fig.add_trace(go.Scatter(
        x=dataframe['Date'], 
        y=dataframe['High'], 
        mode='lines', 
        name='High', 
        line=dict(width=2, color='#0078ff')
    ))
    
    # 4. Low Price Line
    fig.add_trace(go.Scatter(
        x=dataframe['Date'], 
        y=dataframe['Low'], 
        mode='lines', 
        name='Low', 
        line=dict(width=2, color='red')
    ))
    
    # 5. 50-Period SMA Line
    fig.add_trace(go.Scatter(
        x=dataframe['Date'], 
        y=dataframe['SMA_50'], 
        mode='lines', 
        name='SMA 50', 
        line=dict(width=2, color='purple')
    ))
    
    # Update layout settings
    fig.update_xaxes(rangeslider_visible=True)
    fig.update_layout(
        height=500, 
        margin=dict(l=0, r=0, t=20, b=0), 
        plot_bgcolor='white', 
        paper_bgcolor='#e1efff', 
        legend=dict(
            yanchor="top",
            xanchor="right"
        )
    )
    
    # The return fig statement is cut off but implied
    return fig

def MACD(dataframe, num_period):
    # Calculate MACD, MACD Signal, and MACD Histogram
    # (Assumes 'pandas_ta' is imported as 'pta')
    macd = pta.macd(dataframe['Close']).iloc[:,0]
    macd_signal = pta.macd(dataframe['Close']).iloc[:,1]
    macd_hist = pta.macd(dataframe['Close']).iloc[:,2]
    
    # Assign the calculated series back to the DataFrame
    dataframe['MACD'] = macd
    dataframe['MACD Signal'] = macd_signal
    dataframe['MACD Hist'] = macd_hist
    
    # Filter the DataFrame based on the selected time period
    dataframe = filter_data(dataframe, num_period)

    fig = go.Figure()

    # 1. MACD Line Plot
    fig.add_trace(go.Scatter(
        x=dataframe['Date'],
        y=dataframe['MACD'], 
        name='MACD', 
        marker_color='orange', 
        line=dict(width=2, color='orange'),
    ))

    # 2. MACD Signal Line Plot (Note: The name 'Overbought' appears to be a typo/copy-paste error from the RSI function in the original code, but I'll replicate it as shown)
    fig.add_trace(go.Scatter(
        x=dataframe['Date'],
        y=dataframe['MACD Signal'], 
        name='Overbought', # Likely intended to be 'Signal'
        marker_color='red', 
        line=dict(width=2, color='red', dash='dash'),
    ))
    
    # [Start of truncated MACD Histogram logic]
    # This line sets up a color logic based on the histogram's value (red for negative, green for positive)
    c = ['red' if cl < 0 else 'green' for cl in macd_hist]
    
    # [The MACD Histogram trace would typically follow here, using go.Bar]
    # fig.add_trace(go.Bar(
    #    x=dataframe['Date'],
    #    y=dataframe['MACD Hist'],
    #    name='Histogram',
    #    marker_color=c
    # ))
    # [End of truncated code]

    # Update layout settings
    fig.update_layout(
        height=200,
        plot_bgcolor='white',
        paper_bgcolor = '#e1efff',  # Light blue
        margin=dict(l=0, r=0, t=0, b=0),
        legend=dict(
            orientation="h",
            yanchor="top",
            y=1.02,
            xanchor="right",
            x=1
        )
    )
    
    return fig

def Moving_average_forecast(forecast):
    fig = go.Figure()

    fig.add_trace(go.Scatter(x=forecast.index[:-30], y=forecast['Close'].iloc[:-30],
                             mode='lines',
                             name='Close Price', line = dict(width=2,color='black')))

    fig.add_trace(go.Scatter(x=forecast.index[-31:], y=forecast['Close'].iloc[-31:],
                             mode='lines', name='Future Close Price', line = dict(width=2,color='red')))

    fig.update_xaxes(rangeslider_visible=True)
    fig.update_layout(height = 500,margin=dict(l=0, r=20, t=20, b=0), plot_bgcolor = 'white',paper_bgcolor = '#e1efff',legend=dict(
        yanchor="top",
        xanchor="right"
    ))

    return fig