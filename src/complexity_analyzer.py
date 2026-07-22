import javalang

DECISION_NODE_TYPES = (
    javalang.tree.IfStatement,
    javalang.tree.ForStatement,
    javalang.tree.WhileStatement,
    javalang.tree.DoStatement,
    javalang.tree.SwitchStatementCase,
    javalang.tree.CatchClause,
    javalang.tree.TernaryExpression,
)

METHOD_NODE_TYPES = (
    javalang.tree.MethodDeclaration,
    javalang.tree.ConstructorDeclaration,
)


def compute_complexity(method_node) -> int:
    complexity = 1

    for node_type in DECISION_NODE_TYPES:
        for _, _node in method_node.filter(node_type):
            complexity += 1

    for _, node in method_node.filter(javalang.tree.BinaryOperation):
        if node.operator in ("&&", "||"):
            complexity += 1

    return complexity


def analyze_complexity(files: list[dict]) -> dict:
    result = {}

    for file in files:
        if not file["relative_path"].endswith(".java"):
            continue

        try:
            tree = javalang.parse.parse(file["content"])
        except Exception:
            continue

        blocks = []

        for node_type in METHOD_NODE_TYPES:
            for _, node in tree.filter(node_type):
                complexity = compute_complexity(node)
                blocks.append({
                    "name": node.name,
                    "complexity": complexity,
                    "line_number": node.position.line if node.position else None,
                    "risk": classify_complexity(complexity)
                })

        if blocks:
            result[file["relative_path"]] = blocks

    return result


def classify_complexity(score: int) -> str:
    if score <= 5:
        return "low"
    if score <= 10:
        return "medium"
    return "high"
