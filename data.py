# Colab-ready ARIMAX analysis for:
# "ASSESSING THE IMPACT OF RAINFALL PATTERN ON CHOLERA OUTBREAK IN LILONGWE DISTRICT"
# ----------------------------------------------------------------------------------
# Install required packages (run once in Colab)
!pip install --quiet pmdarima statsmodels matplotlib pandas seaborn scipy

# ---------------------------------------------------------
# 1) Imports
# ---------------------------------------------------------
import io
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from statsmodels.graphics.tsaplots import plot_acf, plot_pacf
import statsmodels.api as sm
from statsmodels.tsa.stattools import adfuller, acf, ccf
from pmdarima import auto_arima
from sklearn.metrics import mean_absolute_error, mean_squared_error
from scipy import stats
import warnings
warnings.filterwarnings("ignore")
sns.set(style="whitegrid")

# ---------------------------------------------------------
# 2) Paste your data here as CSV text (the cell will parse it)
#    -> If you already have a CSV file, replace this step with pd.read_csv("path")
# ---------------------------------------------------------
csv_text = """Period_ID,Period_Name,Period_Code,Confirmed_Cases,rainfall_mm,temperature_c
201801,18-Jan,201801,73,119.466,20.884
201802,18-Feb,201802,144,222.047,21.076
201803,18-Mar,201803,81,241.149,20.506
201804,18-Apr,201804,37,94.439,19.195
201805,18-May,201805,0,5.017,18.57
201806,18-Jun,201806,0,0,16.432
201807,18-Jul,201807,0,2.404,15.788
201808,18-Aug,201808,0,0.987,18.879
201809,18-Sep,201809,0,0,21.789
201810,18-Oct,201810,0,8.429,21.968
201811,18-Nov,201811,0,73.777,22.934
201812,18-Dec,201812,0,283.111,21.241
201901,19-Jan,201901,0,403.514,20.735
201902,19-Feb,201902,0,235.848,20.88
201903,19-Mar,201903,0,318.121,20.556
201904,19-Apr,201904,1,112.378,20.126
201905,19-May,201905,861,5.11,18.368
201906,19-Jun,201906,0,1.288,15.948
201907,19-Jul,201907,0,0.202,16.23
201908,19-Aug,201908,0,0.029,18.747
201909,19-Sep,201909,0,0,20.556
201910,19-Oct,201910,0,7.064,23.584
201911,19-Nov,201911,0,81.635,23.828
201912,19-Dec,201912,0,171.603,21.673
202001,20-Jan,202001,0,257.394,20.722
202002,20-Feb,202002,0,220.03,21.044
202003,20-Mar,202003,0,60.74,20.556
202004,20-Apr,202004,0,22.072,20.554
202005,20-May,202005,0,1.94,18.63
202006,20-Jun,202006,0,6.146,16.59
202007,20-Jul,202007,0,3.735,15.517
202008,20-Aug,202008,22,0,18.315
202009,20-Sep,202009,0,0.722,20.84
202010,20-Oct,202010,0,14.504,23.215
202011,20-Nov,202011,0,17.56,24.83
202012,20-Dec,202012,0,227.875,22.199
202101,21-Jan,202101,0,310.364,20.83
202102,21-Feb,202102,0,284.766,20.993
202103,21-Mar,202103,0,336.366,19.876
202104,21-Apr,202104,0,23.753,19.104
202105,21-May,202105,230,5.878,16.852
202106,21-Jun,202106,0,1.034,16.016
202107,21-Jul,202107,0,1.38,15.401
202108,21-Aug,202108,0,0.085,18.079
202109,21-Sep,202109,0,0,20.627
202110,21-Oct,202110,0,6.787,22.99
202111,21-Nov,202111,0,54.963,24.731
202112,21-Dec,202112,7,51.478,24.629
202201,22-Jan,202201,0,342.752,20.516
202202,22-Feb,202202,0,362.407,20.02
202203,22-Mar,202203,0,159.877,20.296
202204,22-Apr,202204,1,352.462,19.935
202205,22-May,202205,0,0.516,18.065
202206,22-Jun,202206,0,4.778,15.268
202207,22-Jul,202207,0,0,15.756
202208,22-Aug,202208,0,0.026,17.904
202209,22-Sep,202209,197,1.241,19.93
202210,22-Oct,202210,8,3.438,23.389
202211,22-Nov,202211,11,69.196,23.385
202212,22-Dec,202212,112,261.704,20.525
202301,23-Jan,202301,879,336.143,20.304
202302,23-Feb,202302,1415,266.1,20.818
202303,23-Mar,202303,1136,280.259,20.14
202304,23-Apr,202304,537,96.879,19.162
202305,23-May,202305,2,0.953,18.605
202306,23-Jun,202306,0,0.306,17.639
202307,23-Jul,202307,0,0,16.111
202308,23-Aug,202308,0,0.461,18.124
202309,23-Sep,202309,9,0,21.958
202310,23-Oct,202310,6,31.985,24.089
202311,23-Nov,202311,2,35.012,23.269
202312,23-Dec,202312,4,136.848,23.402
"""
df = pd.read_csv(io.StringIO(csv_text), sep=",")
# Quick check
print("Rows loaded:", df.shape[0])
df.head(3)

# ---------------------------------------------------------
# 3) Create a proper datetime index (monthly)
# ---------------------------------------------------------
# We have Period_ID like 201801 (YYYYMM) -> set to first day of month
df['Period_ID'] = df['Period_ID'].astype(str)
df['year'] = df['Period_ID'].str.slice(0,4).astype(int)
df['month'] = df['Period_ID'].str.slice(4,6).astype(int)
df['date'] = pd.to_datetime(df[['year','month']].assign(day=1))
df = df.sort_values('date').set_index('date')
series = df['Confirmed_Cases'].astype(int)
exog_vars = df[['rainfall_mm','temperature_c']].astype(float)
display(df.head())

# ---------------------------------------------------------
# 4) Exploratory plots
# ---------------------------------------------------------
plt.figure(figsize=(12,4))
plt.plot(series, marker='o')
plt.title("Monthly Confirmed Cases (raw)")
plt.ylabel("Confirmed cases")
plt.show()

fig, axs = plt.subplots(2,1,figsize=(12,6), sharex=True)
axs[0].plot(exog_vars['rainfall_mm'], label='rainfall (mm)', marker='o')
axs[0].set_ylabel('rainfall_mm')
axs[1].plot(exog_vars['temperature_c'], label='temperature (C)', marker='o', color='tab:orange')
axs[1].set_ylabel('temperature_c')
plt.suptitle("Exogenous variables")
plt.show()

# distribution & overdispersion check
print("Count summary:")
print(series.describe())
print("\nSkewness:", series.skew(), "Variance:", series.var(), "Mean:", series.mean())

# ---------------------------------------------------------
# 5) Transform target for modeling (counts => log1p)
#    Keep original for interpretation, but model log1p to stabilize variance.
# ---------------------------------------------------------
y = np.log1p(series)  # log(confirmed+1)
plt.figure(figsize=(10,4))
sns.histplot(series, kde=False, bins=30)
plt.title("Histogram of Confirmed_Cases (raw)")
plt.show()

plt.figure(figsize=(10,4))
sns.histplot(y, kde=True)
plt.title("Histogram of log1p(Confirmed_Cases)")
plt.show()

# ---------------------------------------------------------
# 6) Stationarity test on transformed series
# ---------------------------------------------------------
def adf_res(series_in, label="series"):
    result = adfuller(series_in.dropna())
    print(f"ADF test for {label}:")
    print("  ADF stat = %.4f" % result[0])
    print("  p-value = %.4f" % result[1])
    for k,v in [('n_lags',result[2]),('n_obs',result[3])]:
        print(f"  {k} = {v}")
    print()
adf_res(y, "log1p(Confirmed)")

# If non-stationary, auto_arima will consider differences; you can difference manually if needed.

# ---------------------------------------------------------
# 7) ACF / PACF to inspect autocorrelation
# ---------------------------------------------------------
plt.figure(figsize=(12,4))
plot_acf(y.dropna(), lags=36, zero=False)
plt.show()
plt.figure(figsize=(12,4))
plot_pacf(y.dropna(), lags=36, zero=False, method='ywm')
plt.show()

# ---------------------------------------------------------
# 8) Cross-correlation function to find lagged relationships
#    We'll examine correlation between rainfall and cases at lags (rainfall leads cases)
# ---------------------------------------------------------
def cross_corr_plot(x, y, maxlags=12, title="Cross-correlation"):
    # ccf returns correlation of x and y with x leading y? We'll compute ccf manually using numpy correlate for clarity.
    # Use statsmodels ccf gives correlation at positive lags where x leads y.
    cc = ccf(x.fillna(0), y.fillna(0), adjusted=False)[:maxlags+1]
    lags = np.arange(0, maxlags+1)
    plt.figure(figsize=(10,3))
    plt.bar(lags, cc)
    plt.xlabel("Lag (months) -- exog leads target")
    plt.title(title)
    plt.show()
    
cross_corr_plot(exog_vars['rainfall_mm'], y, maxlags=12, title="CCF: rainfall -> log1p(cases)")
cross_corr_plot(exog_vars['temperature_c'], y, maxlags=12, title="CCF: temperature -> log1p(cases)")

# From these plots pick candidate lags for exogenous variables (e.g., rainfall lag 1-3 months).
# We'll create lagged versions: rainfall_lag0, rainfall_lag1, rainfall_lag2, rainfall_lag3

max_lag = 3
exog = exog_vars.copy()
for lag in range(1, max_lag+1):
    exog[f"rainfall_lag{lag}"] = exog_vars['rainfall_mm'].shift(lag)
    exog[f"temp_lag{lag}"] = exog_vars['temperature_c'].shift(lag)

# Drop rows with NaNs for modeling
model_df = pd.concat([y.rename("y"), exog], axis=1).dropna()
print("Modeling rows after lagging:", model_df.shape[0])

# ---------------------------------------------------------
# 9) Auto ARIMA to suggest orders (seasonal monthly data -> season=12)
#    Use exogenous variables (we'll try subset; for speed pick the top candidate cols)
# ---------------------------------------------------------
# Choose which exog columns to try in auto_arima:
candidate_exogs = ['rainfall_mm','rainfall_lag1','rainfall_lag2','temperature_c','temp_lag1']
X_for_auto = model_df[candidate_exogs]

print("Running auto_arima (this may take a bit)...")
auto = auto_arima(model_df['y'],
                  exogenous=X_for_auto,
                  seasonal=True,
                  m=12,
                  max_p=3, max_q=3, max_P=2, max_Q=2,
                  d=None, D=1,
                  trace=True,
                  error_action='ignore',
                  suppress_warnings=True,
                  stepwise=True,
                  information_criterion='aic')
print("Auto ARIMA summary:")
print(auto.summary())

# ---------------------------------------------------------
# 10) Fit SARIMAX with exogenous variables chosen based on auto_arima results & CCF
#     We will:
#       - use the order & seasonal_order from auto_arima
#       - fit on log1p(Confirmed_Cases)
# ---------------------------------------------------------
order = auto.order            # (p,d,q)
seasonal_order = auto.seasonal_order  # (P,D,Q,m)
print("Selected order:", order, "seasonal_order:", seasonal_order)

# Suppose auto suggested exogs: use rainfall_lag1 and rainfall_mm (or others). 
# Here we choose a parsimonious exog set based on CCF:
selected_exogs = ['rainfall_lag1','rainfall_lag2','temperature_c']  # adjust as needed
exog_train = model_df[selected_exogs]

mod = sm.tsa.statespace.SARIMAX(model_df['y'],
                                exog=exog_train,
                                order=order,
                                seasonal_order=seasonal_order,
                                enforce_stationarity=False,
                                enforce_invertibility=False)
res = mod.fit(method='lbfgs')
print(res.summary())

# ---------------------------------------------------------
# 11) Diagnostics: residuals, Ljung-Box, normality
# ---------------------------------------------------------
residuals = res.resid
plt.figure(figsize=(12,4))
plt.plot(residuals)
plt.title("Model residuals")
plt.show()

plt.figure(figsize=(10,4))
sns.histplot(residuals, kde=True)
plt.title("Residual histogram")
plt.show()

print("Residuals summary:")
print(residuals.describe())

# Ljung-Box test for autocorrelation of residuals
from statsmodels.stats.diagnostic import acorr_ljungbox
lb = acorr_ljungbox(residuals, lags=[12], return_df=True)
print("Ljung-Box test:")
print(lb)

# Check residual normality (Jarque-Bera)
jb = stats.jarque_bera(residuals)
print("Jarque-Bera stat: %.4f, p-value: %.4f" % (jb.statistic, jb.pvalue))

# ---------------------------------------------------------
# 12) In-sample fit diagnostics: back-transform predictions
# ---------------------------------------------------------
pred_in = res.predict(start=model_df.index[0], end=model_df.index[-1], exog=exog_train)
# back-transform: exp(pred)-1
pred_in_orig = np.expm1(pred_in)
y_orig = np.expm1(model_df['y'])

plt.figure(figsize=(12,4))
plt.plot(y_orig, label='Observed (orig)')
plt.plot(pred_in_orig, label='Fitted (orig)', linestyle='--')
plt.legend()
plt.title("In-sample observed vs fitted (back-transformed)")
plt.show()

print("In-sample MAE:", mean_absolute_error(y_orig, pred_in_orig))
print("In-sample RMSE:", np.sqrt(mean_squared_error(y_orig, pred_in_orig)))

# ---------------------------------------------------------
# 13) Forecasting ahead (example: forecast next 12 months)
#    You MUST provide exogenous future values for rainfall and temperature.
#    Here we show how to forecast assuming exog forecasts are available (or using last observed or seasonal average).
# ---------------------------------------------------------
h = 12  # forecast horizon (months)
# Option A: naive exog forecast using last observed values repeated
last_exog = exog_vars[selected_exogs].iloc[-1]
exog_forecast_naive = pd.DataFrame([last_exog.values]*h, columns=selected_exogs,
                                   index=pd.date_range(start=df.index.max() + pd.offsets.MonthBegin(1), periods=h, freq='MS'))

# Option B: use monthly climatology (mean by month) to create exog forecasts - often better
climatology = exog_vars[selected_exogs].groupby([exog_vars.index.month]).mean()
months = ((df.index.max().month + np.arange(1, h+1) - 1) % 12) + 1
exog_forecast_clim = pd.DataFrame([climatology.loc[m].values for m in months], columns=selected_exogs,
                                  index=pd.date_range(start=df.index.max() + pd.offsets.MonthBegin(1), periods=h, freq='MS'))

# Choose which exog forecast to use:
exog_future = exog_forecast_clim  # or exog_forecast_naive

# Get forecasts
forecast_res = res.get_forecast(steps=h, exog=exog_future)
forecast_mean_log = forecast_res.predicted_mean
forecast_ci = forecast_res.conf_int()
forecast_mean_orig = np.expm1(forecast_mean_log)
forecast_lower = np.expm1(forecast_ci.iloc[:,0])
forecast_upper = np.expm1(forecast_ci.iloc[:,1])

# Plot
plt.figure(figsize=(12,4))
plt.plot(y_orig, label='Observed')
plt.plot(pred_in_orig, label='Fitted', linestyle='--')
plt.plot(forecast_mean_orig, label='Forecast', marker='o')
plt.fill_between(forecast_mean_orig.index, forecast_lower, forecast_upper, color='gray', alpha=0.3)
plt.legend()
plt.title("Forecast (back-transformed) with 95% CI")
plt.show()

print("Forecast (orig scale):")
print(forecast_mean_orig)

# ---------------------------------------------------------
# 14) Interpretation tips and next steps (printed for you)
# ---------------------------------------------------------
print("""
INTERPRETATION & NEXT STEPS:
- Coefficients: check res.params (exogenous effects) to see how rainfall_lag1/lag2 and temperature influence log1p(cases).
  Back-of-the-envelope: a parameter beta on log1p scale means exp(beta) multiplier on (confirmed+1).
- If residuals show autocorrelation or non-normality, try:
    * alternative exogenous variable specification (lags, cumulative rainfall over k months),
    * transform exog (sqrt rainfall), or
    * use a count model: e.g., a state-space count model or a GLM with AR errors (more advanced).
- For counts with many zeros and bursts (outbreaks), consider:
    * Negative Binomial regression with autoregressive terms (requires specialized packages),
    * or hierarchical Bayesian models for counts (PyMC).
- For causal claims, use careful temporality (exog leading target) and control for confounders (population changes, interventions).
- Validate forecasts with holdout sample: fit on first T-n months, forecast n months, compute MAE/RMSE.
""")

# ---------------------------------------------------------
# 15) Show model coefficients (for quick interpretation)
# ---------------------------------------------------------
print(res.params)
