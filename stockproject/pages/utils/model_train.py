
import yfinance as yf
from statsmodels.tsa.stattools import adfuller
from sklearn.metrics import mean_squared_error, r2_score
from statsmodels.tsa.arima.model import ARIMA
import numpy as np
from sklearn.preprocessing import StandardScaler
from datetime import datetime, timedelta
import pandas as pd


def get_data(ticker):
    stock_data = yf.download(ticker, start='2024-01-01')
    return stock_data['Close']


def stationary_check(close_price):
    # Perform Augmented Dickey-Fuller (ADF) test
    adf_test = adfuller(close_price)
    # Extract and round the p-value
    p_value = round(adf_test[1], 3) 
    return p_value


def get_rolling_mean(close_price):
    # Calculate the 7-day rolling mean, dropping NaNs
    rolling_price = close_price.rolling(window=7).mean().dropna()
    return rolling_price


def get_differencing_order(close_price):
    p_value = stationary_check(close_price)
    d = 0  # Differencing order
    
    # Loop until the data is stationary (p-value <= 0.05)
    while True:
        if p_value > 0.05:
            d += 1
            # Apply differencing
            close_price = close_price.diff().dropna()
            # Re-check stationarity
            p_value = stationary_check(close_price)
        else:
            break
    return d


def fit_model(data, differencing_order):
    # Create and fit the ARIMA model
    model = ARIMA(data, order=(30, differencing_order, 30))
    model_fit = model.fit()
    
    # Get forecast for 30 steps
    forecast_steps = 30
    forecast = model_fit.forecast(steps=forecast_steps)  # Fixed typo: get_forrecast -> forecast
    
    # Return the forecast predictions
    return forecast


def evaluate_model(original_price, differencing_order):
    # Split data: training data gets all except the last 30 points; test data gets the last 30 points
    train_data, test_data = original_price[:-30], original_price[-30:]
    
    # Generate predictions using a fit_model function (defined elsewhere)
    predictions = fit_model(train_data, differencing_order)
    
    # Calculate Root Mean Squared Error (RMSE)
    rmse = np.sqrt(mean_squared_error(test_data, predictions))
    
    # Return the RMSE rounded to 2 decimal places
    return round(rmse, 2)


def scaling(close_price):
    # Initialize the StandardScaler
    scaler = StandardScaler()
    
    # Scale the close price data
    # Reshape is necessary because StandardScaler expects a 2D array
    scaled_data = scaler.fit_transform(np.array(close_price).reshape(-1, 1))
    
    # Return the scaled data and the fitted scaler object
    return scaled_data, scaler


def get_forecast(original_price, differencing_order):
    # Generate predictions using the fit_model function
    predictions = fit_model(original_price, differencing_order)
    
    # Define start and end dates for a 30-day forecast index
    start_date = datetime.now().strftime('%Y-%m-%d')
    end_date = (datetime.now() + timedelta(days=29)).strftime('%Y-%m-%d')
    
    # Create a DateRange index for the forecast
    forecast_index = pd.date_range(start=start_date, end=end_date, freq='D')
    
    # Create a DataFrame for the predictions
    forecast_df = pd.DataFrame(predictions, index=forecast_index, columns=['Close'])
    
    # Return the forecast DataFrame
    return forecast_df


def inverse_scaling(scaler, scaled_data):
    # Convert the scaled data array back to its original, unscaled values
    close_price = scaler.inverse_transform(np.array(scaled_data).reshape(-1, 1))
    return close_price