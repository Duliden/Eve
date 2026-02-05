import logging
import pkgutil
import importlib
import os
from abc import ABC, abstractmethod

logger = logging.getLogger(__name__)

class Plugin(ABC):
    """
    Base class for all plugins.
    """
    def __init__(self, name: str):
        self.name = name
    
    @abstractmethod
    def on_startup(self, app_context):
        """Called when the application starts."""
        pass

    @abstractmethod
    def handle_command(self, text: str):
        """
        Process input text.
        Returns:
            str: Response text if handled, None otherwise.
        """
        pass

class PluginManager:
    def __init__(self):
        self.plugins = []

    def load_plugins(self):
        """Discovers and loads plugins from the plugins directory."""
        logger.info("Loading plugins...")
        plugins_dir = os.path.dirname(__file__)
        
        for _, name, _ in pkgutil.iter_modules([plugins_dir]):
            try:
                module = importlib.import_module(f"plugins.{name}")
                # Look for subclasses of Plugin
                for attr_name in dir(module):
                    attr = getattr(module, attr_name)
                    if isinstance(attr, type) and issubclass(attr, Plugin) and attr is not Plugin:
                        plugin_instance = attr()
                        self.register_plugin(plugin_instance)
            except Exception as e:
                logger.error(f"Failed to load plugin {name}: {e}")

    def register_plugin(self, plugin: Plugin):
        self.plugins.append(plugin)
        logger.info(f"Registered plugin: {plugin.name}")

    def notify_startup(self, app_context):
        for plugin in self.plugins:
            try:
                plugin.on_startup(app_context)
            except Exception as e:
                logger.error(f"Error in plugin {plugin.name} on_startup: {e}")

    def process_command(self, text: str) -> str:
        """Asks plugins if they want to handle the command."""
        for plugin in self.plugins:
            try:
                response = plugin.handle_command(text)
                if response:
                    logger.info(f"Plugin {plugin.name} handled command: {text}")
                    return response
            except Exception as e:
                logger.error(f"Error in plugin {plugin.name} handle_command: {e}")
        return None
