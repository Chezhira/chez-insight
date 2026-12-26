"""Display and export views. The source ledger stays in GBP."""
from io import BytesIO
import pandas as pd
import xlsxwriter

UNITS = {'Actuals':1, 'Thousands':1000, 'Millions':1000000}
DEDUCT = set('Discount Product Inbound Landed Delivery Fees Ads Returns Overhead'.split())
CASH = DEDUCT | set('List Sales Gross Contribution EBITDA Cost Spend Budget Expected Posted Gap Net_gap'.split()) | {'Stock £','Excess £','Over budget','Base £','Target £'}
COUNT = {'Units','On hand','Reorder','Exceptions'}
LABEL = dict(List='Gross sales',Discount='Discounts',Sales='Net revenue',Landed='Landed cost',
             Gross='Gross profit',Net_gap='Net gap',Ads='Advertising',Fees='Payment fees',
             Cost='Unit cost',Returns='Returns cost')
LABEL.update({'Margin %':'Contribution margin','Stock £':'Stock value','Excess £':'Excess value',
              'Base £':'Baseline','Target £':'Target','Cover days':'Stock cover'})
FORMAT = CASH | COUNT | {'Margin %','Cover days'}


def display(n, prefix='£', suffix='', places=2):
    if pd.isna(n) or round(float(n), places) == 0:
        return '—'
    value = f'{prefix}{abs(n):,.{places}f}{suffix}'
    return f'({value})' if n < 0 else value


def fmt(c, scale):
    if c in COUNT:
        return lambda n: display(n,'','',0)
    if c == 'Cover days':
        return lambda n: display(n,'',' days',0)
    if c == 'Margin %':
        return lambda n: display(n,'','%')
    return lambda n: display(n / (1 if c=='Cost' else scale))


def statement(source, total=True):
    df = source.reset_index(drop=True).copy()
    for c in DEDUCT.intersection(df.columns):
        df[c] = -df[c]
    if total:
        row = {c:df[c].sum() for c in df if c in (CASH | COUNT) - {'Cost'}}
        if 'Margin %' in df and row.get('Sales'):
            row['Margin %'] = 100 * row['Contribution'] / row['Sales']
        first = df.columns[0]
        if pd.api.types.is_numeric_dtype(df[first]):
            df[first] = df[first].astype(str)
        row[first] = 'Total'
        df=df.reindex(range(len(df)+1))
        for col,value in row.items():
            df.at[len(df)-1,col]=value
    return df


def adverse(c,v):
    return ((c in {'Over budget','Excess £'} and v>0) or
            (c in {'Gap','Net_gap'} and v!=0) or
            (c in {'Margin %','Gross','Contribution','EBITDA'} and v<0))


def styled(df,scale):
    fields = [c for c in df if c in FORMAT]
    view=df.style.format({c:fmt(c,scale) for c in fields},na_rep='')
    for c in fields:
        if c in {'Over budget','Excess £','Gap','Net_gap','Margin %','Gross','Contribution','EBITDA'}:
            view=view.map(lambda v,k=c:'color:#9b2226;background-color:#ffe6e3' if adverse(k,v) else '',subset=[c])
    if len(df) and df.iloc[-1,0]=='Total':
        view=view.set_properties(subset=pd.IndexSlice[[df.index[-1]],:],**{'background-color':'#cceee7','font-weight':'bold'})
    return view


def workbook(df,title):
    buffer=BytesIO()
    with xlsxwriter.Workbook(buffer,{'strings_to_formulas':False,'strings_to_urls':False,'constant_memory':True}) as book:
        sheet=book.add_worksheet('Report')
        sheet.freeze_panes(2,1)
        header=book.add_format({'bold':True,'bg_color':'#10394A','font_color':'white'})
        sheet.write(0,0,title+' | GBP actuals | Synthetic data',header)
        cache={}
        for j,c in enumerate(df):
            sheet.set_column(j,j,24)
            sheet.write(1,j,LABEL.get(c,c),header)
        for i,row in enumerate(df.itertuples(index=False,name=None),2):
            for j,(c,v) in enumerate(zip(df,row)):
                if pd.isna(v):
                    continue
                spec = ('"£"#,##0.00' if c in CASH else '#,##0' if c in COUNT else
                        '0.00%' if c=='Margin %' else '0" days"' if c=='Cover days' else
                        'yyyy-mm-dd' if c=='Date' else None)
                total=row[0]=='Total'
                bad=adverse(c,v)
                key=(spec,total,bad)
                if key not in cache:
                    options={'bold':total}
                    if spec:
                        options['num_format']=spec if c=='Date' else spec+';('+spec+');"—"'
                    if total: options['bg_color']='#cceee7'
                    if bad: options['font_color']='#9b2226'
                    cache[key]=book.add_format(options)
                sheet.write(i,j,v/100 if c=='Margin %' else v,cache[key])
    return buffer.getvalue()
