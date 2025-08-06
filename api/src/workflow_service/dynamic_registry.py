from typing import Dict, Callable, Any
import logging

logger = logging.getLogger("dynamic_registry")

# Registry Storage
DYNAMIC_REGISTRIES: Dict[str, Dict[str, Callable]] = {
    "agent": {},
    "tool": {}
}

def register_action(registry_type: str, action_name: str):
    """
    Decorator to register a dynamic action into the registry.
    Usage:
        @register_action('agent', 'summarize_text')
        async def summarize_text(...):
            ...
    """
    def decorator(func: Callable):
        if registry_type not in DYNAMIC_REGISTRIES:
            DYNAMIC_REGISTRIES[registry_type] = {}
        DYNAMIC_REGISTRIES[registry_type][action_name] = func
        logger.info(f"Registered {action_name} in {registry_type.upper()} registry.")
        return func
    return decorator

def get_dynamic_registry(registry_type: str) -> Dict[str, Callable[[str, Dict[str, Any]], Any]]:
    if registry_type not in DYNAMIC_REGISTRIES:
        raise ValueError(f"Unknown registry type: {registry_type}")
    return DYNAMIC_REGISTRIES[registry_type]