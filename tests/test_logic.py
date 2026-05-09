import pytest
from domain.models import Product
from services.bot_service import cheapest_product

def test_cheapest_product():
    products = [
        Product("Expensive", "100.5", "1.jpg"),
        Product("Cheap", "10.0", "2.jpg"),
        Product("Medium", "50.0", "3.jpg")
    ]
    result = cheapest_product(products)
    
    assert result.name == "Cheap"
    assert float(result.price) == 10.0
    
def test_empty_list():
    assert cheapest_product([]) is None

