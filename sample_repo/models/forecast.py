import pandas as pd
import numpy as np
from statsmodels.tsa.arima.model import ARIMA
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from prophet import Prophet
from sklearn.metrics import mean_absolute_error, mean_squared_error


def forecast_arima(series, order=(1, 1, 1), steps=30):
    model = ARIMA(series, order=order)
    fitted = model.fit()
    forecast = fitted.forecast(steps=steps)
    return forecast, fitted


def forecast_prophet(df, date_col, value_col, periods=30):
    prophet_df = df[[date_col, value_col]].rename(
        columns={date_col: "ds", value_col: "y"}
    )
    model = Prophet(
        yearly_seasonality=True,
        weekly_seasonality=True,
        daily_seasonality=False,
    )
    model.fit(prophet_df)
    future = model.make_future_dataframe(periods=periods)
    forecast = model.predict(future)
    return forecast, model


def forecast_exponential_smoothing(series, seasonal_periods=7, steps=30):
    model = ExponentialSmoothing(
        series,
        seasonal="add",
        seasonal_periods=seasonal_periods,
    )
    fitted = model.fit()
    forecast = fitted.forecast(steps=steps)
    return forecast, fitted


def evaluate_forecast(actual, predicted):
    mae = mean_absolute_error(actual, predicted)
    rmse = np.sqrt(mean_squared_error(actual, predicted))
    return {"mae": mae, "rmse": rmse}
