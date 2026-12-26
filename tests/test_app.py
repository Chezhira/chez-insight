from pathlib import Path
import pytest
from streamlit.testing.v1 import AppTest


@pytest.fixture(scope="module")
def app():
    return AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60).run()


@pytest.mark.parametrize("screen", [
    "Group performance", "Order margins", "Pricing lab", "Inventory",
    "Procurement", "Reconciliation", "Close review", "Growth & cash", "Finance desk"
])
def test_screen(app, screen):
    app.radio[0].set_value(screen).run()
    assert not app.exception
    assert any(title.value == screen for title in app.title)


def test_growth_integration(app):
    app.radio[0].set_value("Growth & cash").run()
    app.selectbox[1].select("Willow").run()
    assert app.number_input[0].value < 10
    app.toggle[0].set_value(True).run()
    assert "£1.64m" in app.info[0].value
    app.slider[2].set_value(90).run()
    assert "£0.00m" in app.info[0].value


def test_dashboard_shortcut(app):
    app.radio[0].set_value("Group performance").run()
    next(b for b in app.button if "Model growth" in b.label).click().run()
    assert not app.exception
    assert app.radio[0].value == "Growth & cash"
