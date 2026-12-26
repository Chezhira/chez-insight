from reporting import *
import streamlit as st
import plotly.express as px
from engine import *
st.set_page_config(page_title='Chez Insight · Retail finance',page_icon='📊',layout='wide')
st.markdown("""<style>
.block-container{padding-top:4rem;max-width:1480px}
[data-testid=stMetric]{background:#10394a;padding:16px;border-radius:12px;border-top:3px solid #49c9ad}
[data-testid=stMetric] *{color:white!important}
[data-testid=stMetricValue] div{font-size:clamp(1.05rem,2vw,2rem);font-variant-numeric:tabular-nums}
[data-testid=stPlotlyChart]{border:1px solid #dfe7eb;border-radius:14px;overflow:hidden}
h1{letter-spacing:-1px}
</style>""",unsafe_allow_html=True)
@st.cache_data
def data(): return model()
d=data()
pages=['Group performance','Order margins','Pricing lab','Inventory','Procurement','Reconciliation','Close review','Growth & cash','Finance desk']
st.sidebar.header('Chez Insight')
st.sidebar.caption('CHEZ SOLUTIONS  /  RETAIL FINANCE')
p=st.sidebar.radio('Workspace',pages,key='page')
st.sidebar.divider()
year=st.sidebar.selectbox('Year',[2026,2025])
brand=st.sidebar.selectbox('Brand',['All',*d.Brand.unique()])
unit=st.sidebar.selectbox("Table units",list(UNITS))
x=d[d.Year==year]
if brand!='All': x=x[x.Brand==brand]
i=pages.index(p)
st.sidebar.markdown('[Source & tests ↗](https://github.com/Chezhira/chez-insight)')
st.caption(f'SYNTHETIC DATA   /   GBP EX VAT   /   {year}   /   {"All brands" if brand=="All" else brand}   /   {len(x):,} orders')
def navigate(page):
    st.session_state.page=page
st.title(p)
def money(v):
    return display(v/1e6,'£','m') if abs(v)>=1e6 else display(v)
def metrics(**kw):
    for col,(k,v) in zip(st.columns(len(kw)),kw.items()):
        col.metric(k.replace('_',' '),display(v,'','',0) if isinstance(v,int) else v)
def table(t):
    total=i in (0,1,2,3,4,8)
    df=statement(t,total)
    scale=UNITS[unit]
    st.caption(f'GBP · {unit} · Deductions in parentheses · Exports in actuals' + (' · Unit cost in actuals' if 'Cost' in df else ''))
    shown=df
    if len(t)>500:
        page=st.number_input('Page of 500 rows',1,(len(t)+499)//500,1)
        shown=df.iloc[(page-1)*500:page*500]
        if total:
            shown=pd.concat([shown,df.tail(1)]).drop_duplicates()
        st.caption('Sorting applies to this page. Totals and exports cover the entire selection.')
    config={c:st.column_config.Column(LABEL.get(c,c),pinned=j==0,width=175 if c in FORMAT else 135) for j,c in enumerate(df)}
    st.dataframe(styled(shown,scale),column_config=config,hide_index=True,width='stretch')
    left,right=st.columns(2)
    left.download_button('Download Excel',lambda:workbook(df,p),p+'.xlsx',mime='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',on_click='ignore')
    right.download_button('Export raw CSV',t.round(2).to_csv(index=False),p+'.csv',on_click='ignore')
def chart(t,a,b):
    frame=t.copy()
    frame[a]=frame[a].astype(str)
    if a=='Month':
        frame[a]=pd.to_datetime(frame[a]).dt.strftime('%b')
    fig=px.bar(frame,x=a,y=b,color_discrete_sequence=['#007b73','#dc862b'],barmode='group',height=320)
    fig.update_layout(paper_bgcolor='white',plot_bgcolor='white',font_color='#244052',
        legend=dict(orientation='h',y=1.16,title_text=''),margin=dict(l=20,r=20,t=36,b=28))
    fig.update_xaxes(type='category',title=None if a!='Supplier' else 'Supplier ID')
    fig.update_yaxes(title='Inventory (£m)' if a=='Plan' else None,tickprefix='£' if a!='Plan' else '',gridcolor='#e3eaee')
    fig.update_traces(hovertemplate='%{x} · £%{y:,.2f}'+('m' if a=='Plan' else '')+'<extra>%{fullData.name}</extra>')
    st.plotly_chart(fig,theme=None,config={'displayModeBar':False})
sales=x.Sales.sum()
cm=x.Contribution.sum()
if i==0:
    metrics(Sales=money(sales),Gross_margin=f'{x.Gross.sum()/sales:.2%}',Contribution=money(cm),EBITDA=money(x.EBITDA.sum()))
    st.subheader('Monthly contribution and EBITDA')
    m=x.groupby('Month')[['Sales','Gross','Contribution','EBITDA']].sum().reset_index()
    chart(m,'Month',['Contribution','EBITDA'])
    neg=x[x.Contribution<0]
    st.info(f'{len(neg):,} orders lost {money(-neg.Contribution.sum())} in total before overhead. Open Order margins to investigate.')
    left,right=st.columns(2)
    left.button('Investigate order margins →',on_click=navigate,args=('Order margins',),width='stretch')
    right.button('Model growth & cash →',on_click=navigate,args=('Growth & cash',),type='primary',width='stretch')
    with st.expander('Monthly figures and CSV export'):
        table(m)
elif i==1:
    key=st.selectbox('Analyse by','Brand SKU Channel Supplier Campaign Carrier Region Order'.split())
    if st.checkbox('Loss-making orders only'): x=x[x.Contribution<0]
    t=x.groupby(key)[['List','Discount','Sales','Landed','Gross','Delivery','Fees','Ads','Returns','Contribution']].sum().reset_index()
    t['Margin %']=100*t.Contribution/t.Sales
    table(t.sort_values('Contribution'))
elif i==2:
    sku=st.selectbox('SKU',sorted(x.SKU.unique()))
    a=x[x.SKU==sku]
    change=st.slider('Price change %',-30,30,-10)
    ship=st.slider('Delivery cost change %',-20,50,0)
    new=a.Contribution.mean()+(a.Sales-a.Fees-a.Returns).mean()*change/100-a.Delivery.mean()*ship/100
    metrics(Current_unit=money(a.Contribution.mean()),New_unit=money(new),Break_even_CAC=money(new+a.Ads.mean()))
    if new>0 and a.Contribution.sum()>0: st.success(f'Preserve contribution with {int(np.ceil(a.Contribution.sum()/new)):,} orders versus {len(a)} today.')
    else: st.warning('No positive contribution target or non-positive proposed unit margin. Review pricing before scaling.')
    st.caption('Fees and expected return costs scale with price. Other costs stay fixed except for the delivery adjustment.')
    table(a)
elif i in (3,4):
    t=x.groupby(['SKU','Supplier','Warehouse']).agg(Units=('Order','size'),Cost=('Landed','mean'),Gross=('Gross','sum'),Spend=('Landed','sum')).reset_index()
    if i==3:
        days=st.slider('Target cover in days',20,180,70)
        t['On hand']=1+t.SKU*17%19
        t['Cover days']=365*t['On hand']/t.Units
        t['Stock £']=t['On hand']*t.Cost
        t['Excess £']=(t['On hand']-np.ceil(t.Units*days/365)).clip(lower=0)*t.Cost
        t['Reorder']=(np.ceil(t.Units*days/365)-t['On hand']).clip(lower=0)
        metrics(Stock=money(t['Stock £'].sum()),Above_target=money(t['Excess £'].sum()),Reorder_units=int(t.Reorder.sum()))
        st.caption('Synthetic year-end snapshot. Excess at cost is potential exposure, not guaranteed cash.')
        table(t.sort_values('Excess £',ascending=False))
    else:
        t['Budget']=t.Spend*(.94+t.Supplier%11/100)
        g=t.groupby('Supplier')[['Spend','Budget']].sum().reset_index()
        g['Over budget']=g.Spend-g.Budget
        st.caption('Landed cost of delivered units used as a buying proxy. Positive variances are adverse.')
        chart(g.nlargest(8,'Over budget'),'Supplier','Over budget')
        table(g.sort_values('Over budget',ascending=False))
elif i in (5,6):
    e=checks(x)
    state=st.session_state.setdefault('log',{})
    e['Review']=[state.get(str(o),('Open',''))[0] for o in e.Order]
    e['Evidence']=[state.get(str(o),('',''))[1] for o in e.Order]
    if i==5:
        order=st.selectbox('Exception order',e.Order.tolist())
        a=e[e.Order==order].iloc[0]
        st.write(f'{a.Rule} · {a.Owner} · Expected £{a.Expected:,.2f} · Posted £{a.Posted:,.2f}')
        note=st.text_input('Evidence reference and explanation',a.Evidence,key=f'n{order}')
        status=st.selectbox('Decision',['Open','Investigating','Reviewed'],index=['Open','Investigating','Reviewed'].index(a.Review),key=f's{order}')
        if st.button('Record review',disabled=not note.strip()):
            state[str(order)]=(status,note)
            st.rerun()
        st.caption('Session only. Export before closing. Review does not correct the ledger.')
        table(e)
    else:
        st.warning('Close on hold • source differences remain. Reviewed items still require correction and retesting.')
        metrics(Checks=len(x)*7,Exceptions=len(e),Reviewed=int((e.Review=='Reviewed').sum()))
        table(e.groupby('Rule').agg(Exceptions=('Gap','size'),Net_gap=('Gap','sum')).reset_index())
        st.write('Unique orders',x.Order.is_unique,' • Contribution identity',bool(np.allclose(x.Gross-x.Delivery-x.Ads-x.Fees-x.Returns,x.Contribution)))
elif i==7:
    preset=st.toggle('Original £50m case • fixed group baseline')
    base,gm,eb=(34.3,.4,.08) if preset else (sales/1e6,x.Gross.sum()/sales,x.EBITDA.sum()/sales)
    scope='Original group' if preset else f'{year} · {brand}'
    st.caption(f'{scope} · £{base:.2f}m sales · {gm:.1%} gross margin · {eb:.1%} EBITDA margin. Base assumptions use 90 stock, 7 collection and 30 supplier days.')
    a,b=st.columns(2)
    with a:
        r=st.number_input('Target sales (£m)',0.1,500.,50. if preset or brand=='All' else round(base*1.2,2),.1,key=scope+'sales')
        m=st.slider('Gross margin %',0.,90.,round(float(gm*100),2),.01,key=scope+'gm')
        e=st.slider('EBITDA margin %',-30.,60.,round(float(eb*100),2),.01,key=scope+'eb')
        cap=st.number_input('Capital spend (£m)',0.,100.,1. if preset or brand=='All' else .2,.1,key=scope+'cap')
    with b:
        days=st.slider('Stock days',10,200,70)
        ar=st.slider('Collection days',0,120,7)
        ap=st.slider('Supplier days',0,120,30)
    stock,wc=growth(r,m/100,days,ar,ap)
    initial,w0=growth(base,gm,90,7,30)
    same=growth(r,m/100,90,ar,ap)[0]
    cash=r*e/100-(wc-w0)-cap
    metrics(Target_EBITDA=money(r*e*1e4),Extra_funding=money((wc-w0)*1e6),Cash_after_capex=money(cash*1e6))
    st.info(f'{days} days of inventory require £{abs(same-stock):.2f}m {"less" if days<=90 else "more"} than 90 days at target sales. Check supplier lead times before changing orders.')
    if e>m: st.warning('EBITDA exceeds gross profit. Review the independent margin assumptions.')
    chart(pd.DataFrame({'Plan':['Baseline','Target at 90 days','Proposed target'],'Inventory (£m)':[initial,same,stock]}),'Plan','Inventory (£m)')
    st.caption('Annual cash proxy equals EBITDA less incremental operating funding and capex. Excludes tax, financing and other cash flows.')
    table(pd.DataFrame({'Scope':[scope]*5,'Measure':['Sales','Inventory','Receivables','Payables','Net funding'],'Base £':np.array([base,initial,base*7/365,base*(1-gm)*30/365,w0])*1e6,'Target £':np.array([r,stock,r*ar/365,r*(1-m/100)*ap/365,wc])*1e6}))
else:
    st.caption('Explore the selected orders using pre-calculated financial measures.')
    q=st.selectbox('Question',['Which channel loses the most on negative orders?','Which supplier generates the most gross profit?','Which campaign has the lowest contribution margin?'])
    j=['Which channel','Which supplier','Which campaign'].index(q.split(' loses')[0].split(' generates')[0].split(' has')[0])
    key=['Channel','Supplier','Campaign'][j]
    t=(x[x.Contribution<0] if j==0 else x).groupby(key)[['Sales','Gross','Contribution']].sum().reset_index()
    t['Margin %']=100*t.Contribution/t.Sales
    col=['Contribution','Gross','Margin %'][j]
    t=t.sort_values(col,ascending=j!=1)
    st.info(f'{t.iloc[0][key]} • {LABEL.get(col,col)} = {fmt(col,1)(t.iloc[0][col])}')
    table(t)
    import os,json,urllib.request
    url=os.getenv('AI_URL')
    if url and url.startswith('https://') and st.button('Send summary to configured AI for commentary'):
        try:
            body=dict(model=os.environ['AI_MODEL'],messages=[dict(role='user',content='Use only these synthetic aggregates. Suggest one check without inventing causes. '+q+t.head().to_csv(index=False))])
            req=urllib.request.Request(url,json.dumps(body).encode(),{'Content-Type':'application/json','Authorization':'Bearer '+os.environ['AI_KEY']})
            with urllib.request.urlopen(req,timeout=20) as r: st.text(json.load(r)['choices'][0]['message']['content'])
        except Exception: st.error('AI unavailable. Check the endpoint and credentials.')
