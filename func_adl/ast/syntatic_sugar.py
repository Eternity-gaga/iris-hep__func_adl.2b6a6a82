import ast
from typing import Any, List

from func_adl.util_ast import lambda_build


def resolve_syntatic_sugar(a: ast.AST) ->ast.AST:
    """Transforms python idioms into func_adl statements where it makes sense

    * List comprehensions are turned into `Select` statements
    * Generator expressions are turned into `Select` statements

    Args:
        a (ast.AST): The AST to scan for syntatic sugar

    Returns:
        ast.AST: The resolved syntax
    """
    class Transformer(ast.NodeTransformer):
        def visit_ListComp(self, node: ast.ListComp) -> Any:
            # Convert list comprehension to Select
            return self._convert_comprehension(node)

        def visit_GeneratorExp(self, node: ast.GeneratorExp) -> Any:
            # Convert generator expression to Select
            return self._convert_comprehension(node)

        def _convert_comprehension(self, node):
            # There should be exactly one generator in normal Python
            if len(node.generators) != 1:
                return node
            
            gen = node.generators[0]
            
            # Build the lambda for the select
            lambda_args = [ast.arg(arg=t.id, annotation=None) for t in gen.target]
            lambda_body = node.elt
            
            # Create the lambda
            lambda_expr = lambda_build(lambda_args, lambda_body)
            
            # Create the Select call
            select_call = ast.Call(
                func=ast.Name(id='Select', ctx=ast.Load()),
                args=[lambda_expr],
                keywords=[]
            )
            
            return select_call

    return Transformer().visit(a)
