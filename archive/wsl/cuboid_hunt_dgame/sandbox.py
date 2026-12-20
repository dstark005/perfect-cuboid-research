"""AST restrictions and safe builtins for LLM-generated programs (no numpy dependency)."""
import ast

BANNED_NAMES={'open','exec','eval','compile','__import__','globals','locals','vars','getattr','setattr','delattr','input',
              'breakpoint','exit','quit','os','sys','subprocess','socket','pathlib','shutil','importlib','memoryview','type','object'}
_B=__builtins__ if isinstance(__builtins__,dict) else vars(__builtins__)
SAFE_BUILTINS={k:_B[k] for k in ('abs','min','max','range','len','float','int','sum','enumerate','zip','round','bool','list','tuple','dict','pow','sorted','reversed','any','all','set')}


def check_program(code,required):
    tree=ast.parse(code)
    if not any(isinstance(n,ast.FunctionDef) and n.name==required for n in tree.body):raise ValueError(f'no {required}() function')
    for n in ast.walk(tree):
        if isinstance(n,(ast.Import,ast.ImportFrom,ast.Global,ast.Nonlocal,ast.With,ast.AsyncWith)):raise ValueError(f'forbidden syntax {type(n).__name__}')
        if isinstance(n,ast.Name) and (n.id in BANNED_NAMES or (n.id.startswith('_') and n.id!='_')):raise ValueError(f'forbidden name {n.id}')
        if isinstance(n,ast.Attribute) and n.attr.startswith('_'):raise ValueError('forbidden attribute')
        if isinstance(n,ast.Constant) and isinstance(n.value,str) and '__' in n.value:raise ValueError('forbidden string')
    return True
