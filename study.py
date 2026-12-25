"""Public market anchors and an entirely fictional, matched mortgage book."""
from contextlib import closing
from pathlib import Path
import json
import sqlite3

import geopandas as gpd
import numpy as np
import pandas as pd

HOME = Path(__file__).resolve().parent
SOURCE = 'https://www.qv.co.nz/news/qv-house-price-index-february-2026-home-values-still-holding-steady-for-now/'
# Rate, relative home value change, relative income change.
CASES = {'Base':(.055,0,0),'Rate rise':(.075,0,0),
         'Value fall':(.055,-.15,0),'Combined':(.075,-.15,-.10)}


def payment(balance,rate,years):
    if rate==0:
        return balance/(years*12)
    monthly=rate/12
    return balance*monthly/(-np.expm1(-12*years*np.log1p(monthly)))


def map_data(markets):
    # NZ Transverse Mercator. Use representative locations, not borrower addresses.
    land=gpd.read_file(HOME/'coast.geojson').to_crs(2193)
    pts=gpd.GeoSeries(gpd.points_from_xy(markets.lon,markets.lat),crs=4326).to_crs(2193)
    assert all(p.distance(land.geometry.iloc[0])<15000 for p in pts)
    def xy(x,y):
        return [round((x-1060000)/1000,1),round((6260000-y)/1000,1)]
    contours=[[xy(x,y) for x,y in geom.exterior.coords] for geom in land.geometry.iloc[0].geoms]
    return dict(source=SOURCE,shapes=contours,
                centres={name:xy(p.x,p.y) for name,p in zip(markets.market,pts)})


def book(markets):
    rng=np.random.default_rng(288)
    size=200
    mix=pd.DataFrame({'case_id':range(1,size+1),
        'factor':rng.triangular(.58,.91,1.35,size),
        'orig_lvr':rng.triangular(.43,.76,.96,size).round(4),
        'income':rng.triangular(85000,142000,265000,size).round(),
        'years':rng.choice([15,20,25,30],size)})
    loans=markets[['market','value']].merge(mix,how='cross')
    loans['home']=(loans.value*loans.factor).round(2)
    loans['balance']=(loans.home*loans.orig_lvr).round(2)
    return loans.drop(columns=['factor','value'])


def stress(loans):
    for name,(rate,change,income) in CASES.items():
        x=loans.assign(scenario=name,rate=rate,collateral=(loans.home*(1+change)).round(2),
                       gross=loans.income*(1+income))
        x['payment']=payment(x.balance,rate,x.years)
        x['lvr']=x.balance/x.collateral
        x['payment_share']=x.payment*12/x.gross
        yield x


def main():
    out=HOME/'results'
    out.mkdir(exist_ok=True)
    source=pd.read_csv(HOME/'markets.csv')
    assert len(source)==source.market.nunique()==8 and source.value.min()>0
    geo=map_data(source)
    loans=book(source)
    rows=pd.concat(stress(loans),ignore_index=True)
    assert len(rows)==6400 and not rows.duplicated(['market','case_id','scenario']).any()
    assert payment(120000,0,10)==1000
    for r in rows.iloc[::173].itertuples():
        bal=r.balance
        for _ in range(r.years*12):
            bal=bal*(1+r.rate/12)-r.payment
        assert abs(bal)<.001
    with closing(sqlite3.connect(':memory:')) as db:
        rows.to_sql('positions',db,index=False)
        summary=pd.read_sql_query((HOME/'analysis.sql').read_text(),db)
    grouped=summary.groupby('scenario').sum(numeric_only=True)
    assert (grouped.loans==len(loans)).all() and grouped.exposure.max()-grouped.exposure.min()<.01
    assert grouped.loc['Value fall','underwater']==grouped.loc['Combined','underwater']
    assert grouped.loc['Rate rise','underwater']==grouped.loc['Base','underwater']==0
    assert grouped.loc['Value fall','stretched']==grouped.loc['Base','stretched']
    assert grouped.loc['Combined','stretched']>=grouped.loc['Rate rise','stretched']
    assert (summary.both<=summary[['stretched','underwater']].min(axis=1)).all()
    geo.update(markets=source.to_dict('records'),scenarios=CASES)
    (out/'map.json').write_text(json.dumps(geo,allow_nan=False))
    for name,df in [('loans',loans),('positions',rows),('summary',summary)]:
        assert np.isfinite(df.select_dtypes('number')).all().all()
        df.to_csv(out/(name+'.csv'),index=False,lineterminator='\n',float_format='%.9f')
    print(grouped[['stretched','underwater','both','shortfall']])
    from display import create
    create(HOME,'housing')


if __name__=='__main__':
    main()
