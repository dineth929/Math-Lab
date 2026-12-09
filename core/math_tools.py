import re
import sympy as sp
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)

x, y, z, t = sp.symbols("x y z t")

allowed_names = {
    "x": x, "y": y, "z": z, "t": t,
    "pi": sp.pi, "e": sp.E,
    "sin": sp.sin, "cos": sp.cos, "tan": sp.tan,
    "asin": sp.asin, "acos": sp.acos, "atan": sp.atan,
    "sinh": sp.sinh, "cosh": sp.cosh, "tanh": sp.tanh,
    "sqrt": sp.sqrt, "exp": sp.exp, "log": sp.log, "ln": sp.log,
    "abs": sp.Abs, "factorial": sp.factorial,
}

transforms = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)


def parse(text):
    text = str(text).strip()

    if not text or len(text) > 200:
        raise ValueError("Expression is empty or too long.")

    if re.search(r"[^0-9A-Za-z_+\-*/^().,\s]", text) or "__" in text:
        raise ValueError("Expression contains unsupported characters.")

    words = set(re.findall(r"[A-Za-z_]\w*", text))
    unknown = words - set(allowed_names)
    if unknown:
        raise ValueError("Unknown names: " + ", ".join(sorted(unknown)))

    return parse_expr(text, local_dict=allowed_names, transformations=transforms)


def get_variable(name):
    if not name:
        return x
    return allowed_names.get(name, x)


def run_tool(name, args):
    try:
        if name == "evaluate":
            value = parse(args["expression"])
            exact = sp.simplify(value)
            decimal = sp.N(value, 12)
            return "exact: " + str(exact) + "  |  decimal: " + str(decimal)

        if name == "solve_equation":
            variable = get_variable(args.get("variable"))
            left, _, right = args["equation"].partition("=")
            if right.strip():
                equation = sp.Eq(parse(left), parse(right))
            else:
                equation = sp.Eq(parse(left), 0)
            return "solutions for " + str(variable) + ": " + str(sp.solve(equation, variable))

        if name == "differentiate":
            variable = get_variable(args.get("variable"))
            return str(sp.diff(parse(args["expression"]), variable))

        if name == "integrate":
            variable = get_variable(args.get("variable"))
            expression = parse(args["expression"])
            if "lower" in args and "upper" in args:
                lower = parse(args["lower"])
                upper = parse(args["upper"])
                return str(sp.integrate(expression, (variable, lower, upper)))
            return str(sp.integrate(expression, variable)) + " + C"

        if name == "simplify":
            return str(sp.simplify(parse(args["expression"])))

        if name == "plot_function":
            parse(args["expression"])
            return {"plot": {
                "expression": args["expression"],
                "xmin": args.get("xmin", -10),
                "xmax": args.get("xmax", 10),
            }}

        return "Unknown tool: " + name

    except Exception as error:
        return "Error: " + str(error)


TOOLS = [
    {
        "name": "evaluate",
        "description": "Evaluate a numeric expression exactly and as a decimal.",
        "input_schema": {
            "type": "object",
            "properties": {"expression": {"type": "string"}},
            "required": ["expression"],
        },
    },
    {
        "name": "solve_equation",
        "description": "Solve an equation like 'x^2 - 4x + 3 = 0' for a variable.",
        "input_schema": {
            "type": "object",
            "properties": {
                "equation": {"type": "string"},
                "variable": {"type": "string"},
            },
            "required": ["equation"],
        },
    },
    {
        "name": "differentiate",
        "description": "Differentiate an expression with respect to a variable.",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {"type": "string"},
                "variable": {"type": "string"},
            },
            "required": ["expression"],
        },
    },
    {
        "name": "integrate",
        "description": "Indefinite integral, or definite if lower and upper are given.",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {"type": "string"},
                "variable": {"type": "string"},
                "lower": {"type": "string"},
                "upper": {"type": "string"},
            },
            "required": ["expression"],
        },
    },
    {
        "name": "simplify",
        "description": "Simplify an algebraic expression.",
        "input_schema": {
            "type": "object",
            "properties": {"expression": {"type": "string"}},
            "required": ["expression"],
        },
    },
    {
        "name": "plot_function",
        "description": "Show the graph of y = f(x) to the student on the plotter.",
        "input_schema": {
            "type": "object",
            "properties": {
                "expression": {"type": "string"},
                "xmin": {"type": "number"},
                "xmax": {"type": "number"},
            },
            "required": ["expression"],
        },
    },
]
