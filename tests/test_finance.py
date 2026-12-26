import numpy as np
import pytest
from engine import checks, growth, model


@pytest.fixture(scope="module")
def orders():
    return model()


def test_population(orders):
    assert len(orders) == 80000
    assert orders.Order.is_unique
    assert orders.SKU.nunique() == 1500


@pytest.mark.parametrize("year,total", [(2025, 30100000), (2026, 34300000)])
def test_sales(orders, year, total):
    assert orders.loc[orders.Year == year, "Sales"].sum() == pytest.approx(total, abs=.005)


def test_order_earnings(orders):
    d = orders
    expected = (d.List - d.Discount - d.Product - d.Inbound - d.Delivery
                - d.Fees - d.Ads - d.Returns - d.Overhead)
    np.testing.assert_allclose(d.EBITDA, expected, atol=.005, rtol=0)


def test_exception_values(orders):
    issues = checks(orders)
    assert issues.Order.is_unique
    assert issues.groupby("Rule").size().tolist() == [23] * 7
    np.testing.assert_allclose(issues.Posted - issues.Expected, issues.Gap)
    assert sorted(issues.Gap.unique()) == [-75, -50, -25, 12.5, 37.5, 62.5, 87.5]


def test_filter_preserves_exceptions(orders):
    subset = orders.query("Brand == 'Willow' and Year == 2026")
    all_issues = checks(orders)
    expected = all_issues[all_issues.Order.isin(subset.Order)]
    assert checks(subset).equals(expected.reset_index(drop=True))


def test_clean_orders(orders):
    assert checks(orders.iloc[7:100]).empty


def test_funding_bridge():
    stock, funding = growth(50, .4, 70, 7, 30)
    assert stock == pytest.approx(30 * 70 / 365)
    assert funding == pytest.approx((30 * 70 + 50 * 7 - 30 * 30) / 365)


def test_stock_days_sensitivity():
    high = growth(50, .4, 90, 7, 30)
    low = growth(50, .4, 70, 7, 30)
    assert high[1] - low[1] == pytest.approx(600 / 365)
