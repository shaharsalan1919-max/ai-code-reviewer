import ast, re, textwrap

def safe_parse(code):
    try:
        return ast.parse(code)
    except Exception:
        return None

def has_docstring(tree):
    if not tree:
        return False
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Module)):
            if ast.get_docstring(node):
                return True
    return False

def uses_print(code):
    return bool(re.search(r"\bprint\s*\(", code))

def bare_except(code):
    return bool(re.search(r"except\s*:\s*$", code, flags=re.MULTILINE))

def division_without_check(tree):
    issues = []
    if not tree:
        return issues
    for node in ast.walk(tree):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Div):
            issues.append((getattr(node, "lineno", None), ast.dump(node)))
    return issues

def review_code(code_text):
    code = textwrap.dedent(code_text)
    tree = safe_parse(code)
    summary = f"Detected Python code — {len([l for l in code.splitlines() if l.strip()])} lines."
    issues, suggestions = [], []

    if not tree:
        return {"summary": summary, "issues": ["Syntax errors detected."], "suggestions": ["Fix code syntax."]}
    if not has_docstring(tree):
        issues.append("Missing docstrings.")
        suggestions.append("Add docstrings for clarity.")
    if uses_print(code):
        suggestions.append("Avoid print(); use logging instead.")
    if bare_except(code):
        issues.append("Bare except found.")
        suggestions.append("Use specific exception types.")
    if division_without_check(tree):
        issues.append("Possible division by zero.")
        suggestions.append("Add zero checks or try/except handling.")
    if not issues:
        issues.append("No major issues detected.")
    if not suggestions:
        suggestions.append("Code looks good!")
    return {"summary": summary, "issues": issues, "suggestions": suggestions}
