from io import BytesIO
from openpyxl import load_workbook
import pandas as pd
import pytest
from reporting import statement, workbook, fmt, display


def test_formats():
    assert display(7114300.61)=='£7,114,300.61'
    assert display(-640069.13)=='(£640,069.13)'
    assert display(0)=='—'
    assert fmt('Sales',1000000)(6474231.48)=='£6.47'
    assert fmt('Margin %',1000)(-2.3)=='(2.30%)'
    assert fmt('Units',1000)(12450)=='12,450'


def test_excel_numbers_and_margin():
    raw=pd.DataFrame(dict(Brand=['A','B'],Sales=[100,900],Discount=[30,40],
                          Contribution=[-10,180],**{'Margin %':[-10,20]}))
    report=statement(raw)
    sheet=load_workbook(BytesIO(workbook(report,'Report'))).active
    assert sheet.freeze_panes=='B3'
    assert sheet['B5'].value==1000
    assert sheet['C3'].value==-30 and raw.Discount[0]==30
    assert sheet['E5'].value==pytest.approx(.17)
    assert sheet['B5'].font.bold and '£' in sheet['B5'].number_format
