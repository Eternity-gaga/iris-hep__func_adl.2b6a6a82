import ast
from typing import Any, List

from func_adl.util_ast import lambda_build


def resolve_syntatic_sugar(a: ast.AST) -> ast.AST:
    """Transforms python idioms into func_adl statements where it makes sense

    * List comprehensions are turned into `Select` statements
    * Generator expressions are turned into `Select` statements

    Args:
        a (ast.AST): The AST to scan for syntatic sugar

    Returns:
        ast.AST: The resolved syntax
    """

    class syntax_transformer(ast.NodeTransformer):

        def resolve_generator(self, lambda_body: ast.expr, generators: List[ast
            .comprehension], node: ast.AST) ->ast.AST:
            """Translate a list comprehension or a generator to Select statements.

            `[j.pt() for j in jets] -> jets.Select(lambda j: j.pt())`

            Args:
                lambda_body (ast.AST): The target of the lambda expression
                generators (List[ast.comprehension]): The list of generators
                node (ast.AST): The original AST node

            Returns:
                ast.AST: The reformed ast (untouched if no expression detected)
            """
            if len(generators) != 1:
                return node  # Only handle simple cases with one generator
        
            gen = generators[0]
            # Create the lambda function
            lambda_args = [ast.arg(arg=t.id, annotation=None) for t in gen.targets]
            lambda_func = lambda_build(lambda_args, lambda_body)
        
            # Create the Select call
            select_attr = ast.Attribute(value=gen.iter, attr='Select', ctx=ast.Load())
            select_call = ast.Call(func=select_attr, args=[lambda_func], keywords=[])
        
            return select_call

        def visit_ListComp(self, node: ast.ListComp) ->Any:
            """Translate a list comprehension into a Select statement"""
            select_call = self.resolve_generator(node.elt, node.generators, node)
            if select_call is not node:  # Transformation happened
                return select_call
            return node

        def visit_GeneratorExp(self, node: ast.GeneratorExp) ->Any:
            """Translate a generator into a Select statement"""
            select_call = self.resolve_generator(node.elt, node.generators, node)
            if select_call is not node:  # Transformation happened
                return select_call
            return node

    return syntax_transformer().visit(a)
