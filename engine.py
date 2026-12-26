import numpy as np
import pandas as pd

def model():
    rng=np.random.default_rng(42)
    n=80000
    sku=rng.integers(0,1500,n)
    d=pd.DataFrame(dict(Order=np.arange(n)+10001,Date=pd.date_range('2025-01-01','2026-12-31',periods=n).normalize(),
        SKU=sku,Brand=np.array('Willow Alder Haven Cove Birch'.split())[sku%5],
        Supplier=sku//30+1,Warehouse=np.where(sku%3,'North','South'),
        Channel=rng.choice(['Direct','Marketplace','Trade'],n),
        Carrier=rng.choice(['Fleet','Parcel','Two-person'],n),
        Region=rng.choice(['North','South','Midlands','London'],n),
        Campaign=rng.choice(['Search','Social','Organic'],n)))
    d['Year']=d.Date.dt.year
    d['Month']=d.Date.dt.strftime('%Y-%m')
    price=rng.uniform(290,1370,1500)[sku]
    d['List']=price*rng.uniform(.94,1.06,n)
    d['Discount']=d.List*rng.uniform(0,.18,n)
    for y,target in [(2025,30100000),(2026,34300000)]:
        m=d.Year==y
        d.loc[m,['List','Discount']]*=target/(d.List-d.Discount)[m].sum()
    d['Sales']=d.List-d.Discount
    d['Product']=price*rng.uniform(.39,.57,1500)[sku]
    d['Inbound']=price*.055
    d['Delivery']=d.Carrier.map({'Fleet':49,'Parcel':35,'Two-person':99})
    d['Fees']=d.Sales*np.where(d.Channel=='Marketplace',.125,.025)
    d['Ads']=d.Campaign.map({'Search':91,'Social':75,'Organic':0})
    d['Returns']=d.Sales*np.where(sku%7==0,.11,.035)
    d['Landed']=d.Product+d.Inbound
    d['Gross']=d.Sales-d.Landed
    d['Contribution']=d.Gross-d.Delivery-d.Fees-d.Ads-d.Returns
    d['Overhead']=np.where(d.Year==2026,110,95)
    d['EBITDA']=d.Contribution-d.Overhead
    return d

def growth(sales,margin,days,ar,ap):
    cost=sales*(1-margin)
    stock=cost*days/365
    return stock,stock+(sales*ar-cost*ap)/365

def checks(d):
    x=d[['Order','Sales','Fees','Landed','Ads','Returns','EBITDA']].reset_index(drop=True)
    out=[]
    for i,(rule,v,owner) in enumerate([
        ('Delivered vs GL',x.Sales,'Controller'),('Settlement vs bank',x.Sales-x.Fees,'Treasury'),
        ('Warehouse vs GL issue',x.Landed,'Inventory'),('Invoice vs PO',x.Landed,'Buying'),
        ('Ads vs GL',x.Ads,'Marketing'),('Return cost vs credit',x.Returns,'Service'),
        ('Estimate vs posted EBITDA',x.EBITDA,'Controller')]):
        expected=(v*100).round().astype(int)
        posted=expected.copy()
        posted.loc[(x.Order-10001)%3500==i]+=(-1)**i*(i+1)*1250
        bad=posted!=expected
        out.append(pd.DataFrame(dict(Rule=rule,Order=x.Order[bad],Owner=owner,Expected=expected[bad]/100,Posted=posted[bad]/100,Gap=(posted-expected)[bad]/100)))
    return pd.concat(out,ignore_index=True)
