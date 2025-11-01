import importlib
import pkgutil
from typing import List, Dict, Any
from .logging import logger

class PluginManager:
    def __init__(self):
        self.plugins: Dict[str, Any] = {}

    def load_plugins(self, package_path: str):
        """Dynamically load plugins from a package directory."""
        try:
            module = importlib.import_module(package_path)
            for _, name, _ in pkgutil.iter_modules(module.__path__):
                full_name = f"{package_path}.{name}"
                self._load_plugin(full_name)
        except Exception as e:
            logger.error(f"Failed to load plugins from {package_path}: {e}")

    def _load_plugin(self, module_name: str):
        try:
            module = importlib.import_module(module_name)
            if hasattr(module, "register"):
                plugin_info = module.register()
                self.plugins[plugin_info["name"]] = plugin_info
                logger.info(f"Loaded plugin: {plugin_info['name']}")
        except Exception as e:
            logger.error(f"Error loading module {module_name}: {e}")

    def execute_hook(self, hook_name: str, *args, **kwargs):
        """Execute a hook across all plugins."""
        results = []
        for name, plugin in self.plugins.items():
            if hook_name in plugin.get("hooks", {}):
                try:
                    res = plugin["hooks"][hook_name](*args, **kwargs)
                    results.append(res)
                except Exception as e:
                    logger.error(f"Plugin {name} hook {hook_name} failed: {e}")
        return results
