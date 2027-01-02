"""Takes single functions out of the harbour generator, so the city is built by the same rules and there is one copy of them."""
import ast, os
GEN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def take(file, names, ns):
    """defines the named top-level functions and values of gen/<file> in ns; they see the arrays of ns"""
    t = ast.parse(open(f'{GEN}/{file}').read()); want = set(names); body = []
    for n in t.body:
        got = {n.name} if isinstance(n, ast.FunctionDef) else {q.id for a in n.targets for q in ast.walk(a) if isinstance(q, ast.Name)} if isinstance(n, ast.Assign) else {ast.unparse(n.value.func.value)} if isinstance(n, ast.Expr) and isinstance(n.value, ast.Call) and isinstance(n.value.func, ast.Attribute) else set()
        if got & want: body.append(n); want -= got if isinstance(n, ast.FunctionDef) else set()
    exec(compile(ast.Module(body, []), file, 'exec'), ns); miss = [n for n in names if n not in ns]; assert not miss, (file, miss)
