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
        def resolve_generator(self, lambda_body: ast.expr, generators: List[ast.
            comprehension], node: ast.AST) ->ast.AST:
            """Translate a list comprehension or a generator to Select statements.

            `[j.pt() for j in jets] -> jets.Select(lambda j: j.pt())`

            Args:
                lambda_body (ast.AST): The target of the lambda expression
                generators (List[ast.comprehension]): The list of generators
                node (ast.AST): The original AST node

            Returns:
                ast.AST: The reformed ast (untouched if no expression detected)
            """
            # Start with the inner-most expression
            current_expr = lambda_body
    
            # Process generators in reverse order (inner to outer)
            for gen in reversed(generators):
                # Create the lambda function for this generator level
                lambda_args = [ast.arg(arg=t.id, annotation=None) for t in gen.targets]
                lambda_func = lambda_build(lambda_args, current_expr)
        
                # Create the Select call
                select_call = ast.Call(
                    func=ast.Attribute(
                        value=self.visit(gen.iter),
                        attr='Select',
                        ctx=ast.Load()
                    ),
                    args=[lambda_func],
                    keywords=[]
                )
        
                current_expr = select_call
    
            return current_expr

        def visit_ListComp(self, node: ast.ListComp) -> Any:
            "Translate a list comprehension into a Select statement"
            a = self.generic_visit(node)

            if isinstance(a, ast.ListComp):
                a = self.resolve_generator(a.elt, a.generators, node)

            return a

        def visit_GeneratorExp(self, node: ast.GeneratorExp) -> Any:
            "Translate a generator into a Select statement"
            a = self.generic_visit(node)

            if isinstance(a, ast.GeneratorExp):
                a = self.resolve_generator(a.elt, a.generators, node)

            return a

    return syntax_transformer().visit(a)
