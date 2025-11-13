import ast
from typing import cast

from func_adl.util_ast import function_call


def _generate_count_call(seq: ast.expr, lambda_string: str=
    'lambda acc,v: acc+1') ->ast.Call:
    """
    Given a sequence, generate an Aggregate call that will count the number
    of items in the sequence.

    seq: The sequence to be counted

    returns:
    agg_ast - An ast call to the Aggregate call.
    """
    # Parse the lambda string into an AST expression
    lambda_ast = ast.parse(lambda_string, mode='eval').body
    
    # Create the Aggregate function call with the sequence and lambda
    return function_call(
        'Aggregate',
        [seq, lambda_ast]
    )


class aggregate_node_transformer(ast.NodeTransformer):
    """
    Look for a few terminals and translate them into calls to Aggregate instead:

        Count()

    """

    def visit_Call(self, node):
        """TODO: Implement this function"""
        # Check if this is a Count() call with no arguments
        if (isinstance(node.func, ast.Name) 
                and node.func.id == 'Count' 
                and len(node.args) == 0 
                and node.keywords == []):
            # Generate the aggregate call for counting
            return _generate_count_call(ast.Name(id='_', ctx=ast.Load()))
        
        # For all other calls, return them unchanged
        return node
