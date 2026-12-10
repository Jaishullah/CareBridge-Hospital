from nursing.schema import expand_registry
from .workflow import ACTIONS

def command_contracts(result, **kwargs):
    return expand_registry(result,"radiology",ACTIONS)
