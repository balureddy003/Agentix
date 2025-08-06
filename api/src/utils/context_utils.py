

import re
from typing import Dict, Any


# Function to resolve placeholders in a string using provided variables.
def resolve_placeholders(input_data: str, variables: Dict[str, Any]) -> str:
    pattern = re.compile(r"\{\{(.*?)\}\}")
    def replacer(match):
        key = match.group(1).strip()
        return str(variables.get(key, f"{{{{{key}}}}}"))
    return pattern.sub(replacer, input_data)


# Function to inject context variables into a state's variables dictionary.
def inject_context_variables(state: Any, new_variables: Dict[str, Any]):
    if hasattr(state, "variables") and isinstance(state.variables, dict):
        state.variables.update(new_variables)
    else:
        raise AttributeError("State object does not have a 'variables' dictionary to inject into.")