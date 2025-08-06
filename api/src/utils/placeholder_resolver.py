import re
from typing import Any, Dict

def resolve_placeholders(input_data: Any, variables: Dict[str, Any]) -> Any:
    def _resolve_string(s: str) -> str:
        matches = re.findall(r"{{(.*?)}}", s)
        for match in matches:
            keys = match.split('.')
            value = variables
            for key in keys:
                value = value.get(key, f"{{{{{match}}}}}")
                if not isinstance(value, dict):
                    break
            s = s.replace(f"{{{{{match}}}}}", str(value))
        return s

    if isinstance(input_data, str):
        return _resolve_string(input_data)
    elif isinstance(input_data, dict):
        return {k: resolve_placeholders(v, variables) for k, v in input_data.items()}
    elif isinstance(input_data, list):
        return [resolve_placeholders(item, variables) for item in input_data]
    return input_data