import importlib
import pkgutil
import inspect
from types import ModuleType

def load_modules(bot, base_package: str, config=None):
    package = importlib.import_module(base_package)

    for _, module_name, is_pkg in pkgutil.walk_packages(package.__path__, package.__name__ + "."):
        module = importlib.import_module(module_name)

        if hasattr(module, "setup") and callable(module.setup):
            sig = inspect.signature(module.setup)
            if len(sig.parameters) == 2:
                module.setup(bot, config)
            else:
                module.setup(bot)
