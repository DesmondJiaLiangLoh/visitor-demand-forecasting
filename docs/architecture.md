# Architecture

## Historical conceptual flow

Daily visitor history → SAS time-series diagnostics → Holt / seasonal ARIMA → period-specific model selection → recurring BI forecasts → planning

## Modern executable reference

Synthetic daily series → rolling validation → horizon routing → held-out evaluation → forward forecasts and BI CSV

See README for evaluation boundaries.
