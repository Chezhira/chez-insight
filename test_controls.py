from decimal import Decimal, ROUND_HALF_EVEN
from engine import model


def test_reference():
    first = model()
    assert first.equals(model())
    for year, expected in [(2025, 30100000), (2026, 34300000)]:
        sales = first.loc[first.Year == year, "Sales"]
        assert sum(Decimal(str(v)) for v in sales).quantize(Decimal("0.01")) == expected
    def cents(x):
        return Decimal(str(x)).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN)
    for row in first.iloc[::113].itertuples():
        net = Decimal(str(row.List)) - Decimal(str(row.Discount))
        landed = Decimal(str(row.Product)) + Decimal(str(row.Inbound))
        gross = net - landed
        contribution = gross - sum(Decimal(str(v)) for v in (row.Delivery, row.Fees, row.Ads, row.Returns))
        for reference, observed in [(net, row.Sales), (landed, row.Landed), (gross, row.Gross),
                                    (contribution, row.Contribution),
                                    (contribution - Decimal(str(row.Overhead)), row.EBITDA)]:
            assert cents(reference) == cents(observed)
