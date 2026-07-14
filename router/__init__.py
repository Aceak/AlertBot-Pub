import os
import importlib
from flask import Blueprint

def register_blueprints(app):
    current_dir = os.path.dirname(__file__)
    for filename in os.listdir(current_dir):
        if filename.endswith(".py") and not filename.startswith("__"):
            module_name = f"router.{filename[:-3]}"
            module = importlib.import_module(module_name)

            for attr in dir(module):
                obj = getattr(module, attr)
                if isinstance(obj, Blueprint):
                    app.register_blueprint(obj)