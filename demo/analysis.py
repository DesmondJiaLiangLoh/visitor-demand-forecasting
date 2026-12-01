import json
from pathlib import Path
import numpy as np
import pandas as pd
from statsmodels.tsa.holtwinters import Holt
from statsmodels.tsa.statespace.sarimax import SARIMAX
from statsmodels.tsa.stattools import adfuller, kpss, acf, pacf
from statsmodels.tsa.seasonal import STL
import warnings
ROOT=Path(__file__).resolve().parents[1]

def fit(y,h):
    a=Holt(y, initialization_method='estimated').fit().forecast(h)
    b=SARIMAX(y,order=(1,1,0),seasonal_order=(1,0,0,7),enforce_stationarity=False).fit(disp=False,maxiter=100)
    pred=b.get_forecast(h)
    if not b.mle_retvals['converged']: warnings.warn('SARIMA optimiser did not converge')
    return np.maximum(0,np.asarray(a)),np.maximum(0,np.asarray(pred.predicted_mean)),np.asarray(pred.conf_int())

def metrics(y,p):
    e=np.asarray(p)-np.asarray(y)
    return dict(mae=float(abs(e).mean()),rmse=float(np.sqrt((e**2).mean())),wape=float(abs(e).sum()/np.abs(y).sum()*100))

def run():
    rng=np.random.default_rng(2012); t=np.arange(560)
    y=np.maximum(100,12000+12*t+3500*np.sin(2*np.pi*(t-4)/7)+1400*np.sin(2*np.pi*t/365)+rng.normal(0,950,len(t))).round()
    dates=pd.date_range('2023-01-01',periods=len(y)); h=28
    # Four validation origins, then two untouched test origins. No future observations in fits.
    val=[]; test=[]
    for origin in [336,364,392,420,448,476,504,532]:
        a,b,_=fit(y[:origin],h); naive=np.resize(y[origin-7:origin],h)
        row=dict(origin=origin,actual=y[origin:origin+h],holt=a,sarima=b,naive=naive)
        (val if origin<504 else test).append(row)
    bands=[(0,7),(7,14),(14,28)]
    routing=[]
    for l,r in bands:
        errors={m:float(np.mean([np.abs(v[m][l:r]-v['actual'][l:r]).mean() for v in val])) for m in ['holt','sarima']}
        routing.append(dict(start=l+1,end=r,model=min(errors,key=errors.get),validation_mae=errors))
    def route(a,b): return np.concatenate([(a if rule['model']=='holt' else b)[l:r] for rule,(l,r) in zip(routing,bands)])
    for v in test: v['routed']=route(v['holt'],v['sarima'])
    scores={m:metrics(np.concatenate([v['actual'] for v in test]),np.concatenate([v[m] for v in test])) for m in ['holt','sarima','naive','routed']}
    a,b,ci=fit(y,h); future=route(a,b)
    train=y[:336]; stl=STL(train,period=7).fit()
    with warnings.catch_warnings():
        warnings.simplefilter('ignore'); kp=kpss(train,regression='ct',nlags='auto')[1]
    result=dict(routing=routing,metrics=scores,validation_origins=[v['origin'] for v in val],test_origins=[v['origin'] for v in test],diagnostics=dict(adf_p=float(adfuller(train)[1]),kpss_trend_p=float(kp),acf=acf(train,nlags=28).tolist(),pacf=pacf(train,nlags=28).tolist(),trend=stl.trend[-56:].tolist(),seasonal=stl.seasonal[-56:].tolist(),residual=stl.resid[-56:].tolist()),history=[dict(date=str(d.date()),actual=float(v)) for d,v in zip(dates[-56:],y[-56:])],forecast=[dict(date=str(d.date()),holt=float(a[i]),sarima=float(b[i]),routed=float(future[i]),sarima_lower=float(ci[i,0]),sarima_upper=float(ci[i,1])) for i,d in enumerate(pd.date_range(dates[-1]+pd.Timedelta(days=1),periods=h))])
    (ROOT/'data').mkdir(exist_ok=True); pd.DataFrame({'date':dates,'visitors':y}).to_csv(ROOT/'data/synthetic_visitors.csv',index=False)
    pd.DataFrame(result['forecast']).to_csv(ROOT/'data/bi_forecast.csv',index=False)
    (ROOT/'results.json').write_text(json.dumps(result,indent=2,allow_nan=False)); return result
if __name__=='__main__': run()
