# Visitor Demand Forecasting & Resource Optimisation (2010–2012)

## Historical professional case study
K Navitas · Hong Kong Disneyland engagement. Original technologies: SAS Enterprise Guide and SAS JMP.

Ex-ante daily visitor forecasting using Holt exponential smoothing and Box-Jenkins seasonal ARIMA, with different models for different forecast periods. Recurring forecasts were integrated into a BI system for pricing, resource allocation and operational planning.

Source: author’s résumé and retrospective confirmation, December 2026. Original code, data, model outputs and exact deployment dates are unavailable. The period is the employment period, not a verified go-live date. No historical accuracy or commercial uplift is asserted.

## Architecture
Historical conceptual flow: Daily visitor history → SAS time-series diagnostics → Holt / seasonal ARIMA → period-specific model selection → recurring BI forecasts → planning.

Modern independent reference: Synthetic daily series → rolling validation → horizon routing → held-out evaluation → forward forecasts and BI CSV.

## Run
```bash
python -m pip install -r requirements.txt
python demo/analysis.py
python -m unittest discover -s demo -v
```
Open `notebooks/reference.ipynb` in Jupyter (install Jupyter separately). Generated CSVs and `results.json` are included. [Interactive demonstration](https://desmondjialiangloh.github.io/visitor-forecast-demo.html).

## Evaluation and limitations
Six rolling validation origins select Holt or SARIMA independently for days 1–7, 8–14 and 15–28. Two later non-overlapping origins evaluate frozen routing, both individual models and weekly seasonal naive. Expanding training windows use only observations available at each origin. SARIMA order (1,1,0)(1,0,0,7) is a modern fixed design choice, not recovered SAS settings. SARIMA intervals are model-specific, not routed forecast intervals. Synthetic planning scenarios are illustrative, not pricing optimisation.

| Model | MAE | RMSE | WAPE % |
|---|---:|---:|---:|
| holt | 4010.04 | 4754.76 | 21.41 |
| sarima | 1358.38 | 1667.71 | 7.25 |
| naive | 908.25 | 1141.48 | 4.85 |
| routed | 1358.38 | 1667.71 | 7.25 |
