import importlib

def test_imports():
    assert importlib.import_module("insurance.fastapi_app")
    assert importlib.import_module("insurance.flask_app")