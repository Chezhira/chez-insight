from engine import *
from streamlit.testing.v1 import AppTest
d=model()
assert len(d)==80000 and d.Order.is_unique and d.SKU.nunique()==1500
assert np.allclose(d.groupby('Year').Sales.sum(),[30100000,34300000])
assert np.allclose(d.EBITDA,d.Sales-d.Product-d.Inbound-d.Delivery-d.Fees-d.Ads-d.Returns-d.Overhead)
a=checks(d)
assert len(a)==161 and a.Order.is_unique
assert round(growth(50,.4,90,7,30)[0]-growth(50,.4,70,7,30)[0],2)==1.64
t=AppTest.from_file('app.py',default_timeout=25).run()
assert not t.exception
for k in t.radio[0].options:
    t.radio[0].set_value(k).run()
    assert not t.exception,k
print('PASS')
t.radio[0].set_value('Growth & cash').run()
t.selectbox[1].select('Willow').run()
assert t.number_input[0].value<10
t.toggle[0].set_value(True).run()
assert '£1.64m' in t.info[0].value
print('Growth integration PASS')
