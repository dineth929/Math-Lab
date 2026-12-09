import re
import io
import base64
import math
import numpy as np
import sympy as sp
from matplotlib.figure import Figure
from matplotlib.backends.backend_agg import FigureCanvasAgg
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor,
)

transformations = standard_transformations + (
    implicit_multiplication_application,
    convert_xor,
)

x = sp.Symbol("x")

words = ["asin", "acos", "atan", "sin", "cos", "tan", "sqrt", "log", "ln", "abs", "pi", "e", "x"]
constants = ["x", "e", "pi"]

def show(number):
    number = float(number)
    if number == 0:
        return "0"
    if number.is_integer() and abs(number) < 1e15:
        return str(int(number))
    return f"{number:.10g}"

def normalize_expr(text):
    text = (
        text.strip()
        .replace("÷", "/")
        .replace("×", "*")
        .replace("−", "-")
        .replace("π", "pi")
        .replace("²", "^2")
    )
    text = re.sub(r"\s*\bmod\b\s*", "%", text)
    return text

def clean_text(text):
    text = normalize_expr(str(text))
    if text == "":
        raise ValueError("Type an expression first.")
    if len(text) > 200:
        raise ValueError("The expression is too long.")
    if re.search(r"[^0-9A-Za-z+\-*/^().,!% ]", text):
        raise ValueError("The expression has a character that is not allowed.")
    for run in re.findall(r"[A-Za-z]+", text):
        if not re.fullmatch(r"(asin|acos|atan|sin|cos|tan|sqrt|log|ln|abs|pi|e|x)+", run):
            raise ValueError("Unknown word: " + run)
    parts = re.findall(r"asin|acos|atan|sin|cos|tan|sqrt|log|ln|abs|pi|e|x|[0-9.]+|\S", text)
    result = ""
    last = ""
    for part in parts:
        if part[0] in "0123456789." and (part.count(".") > 1 or part == "."):
            raise ValueError("Invalid number: " + part)
        last_is_value = last in constants or last == ")" or (last != "" and last[0] in "0123456789.")
        this_is_word = part in words
        this_is_number = part[0] in "0123456789."
        if last_is_value and (this_is_word or this_is_number):
            result += "*"
        result += part
        last = part
    return result

def get_names(degrees):
    if degrees:
        to_rad = lambda u: u * sp.pi / 180
        from_rad = lambda u: u * 180 / sp.pi
    else:
        to_rad = lambda u: u
        from_rad = lambda u: u
    return {
        "e": sp.E,
        "pi": sp.pi,
        "ln": sp.log,
        "log": lambda u, base=10: sp.log(u, base),
        "sqrt": sp.sqrt,
        "abs": sp.Abs,
        "sin": lambda u: sp.sin(to_rad(u)),
        "cos": lambda u: sp.cos(to_rad(u)),
        "tan": lambda u: sp.tan(to_rad(u)),
        "asin": lambda u: from_rad(sp.asin(u)),
        "acos": lambda u: from_rad(sp.acos(u)),
        "atan": lambda u: from_rad(sp.atan(u)),
    }

def read_expression(text, degrees):
    cleaned = clean_text(text)
    try:
        expr = parse_expr(cleaned, local_dict=get_names(degrees), transformations=transformations)
    except Exception:
        raise ValueError("Cannot read that expression. Check the brackets and signs.")
    if expr.has(sp.zoo, sp.nan):
        raise ValueError("The result is undefined (for example, dividing by zero).")
    return expr

def create_math_function(text):
    expr = read_expression(text, False)
    if expr.free_symbols - {x}:
        raise ValueError("Only x can be used as a variable.")
    return sp.lambdify(x, expr, modules=["numpy", "scipy"])

def make_graph(formulas, xmin, xmax, dark=False):
    """Evaluate formulas over [xmin, xmax] and render a Matplotlib PNG data URL."""
    try:
        low = float(xmin)
        high = float(xmax)
    except (TypeError, ValueError):
        raise ValueError("x min and x max must be numbers.")
    if not (math.isfinite(low) and math.isfinite(high)):
        raise ValueError("x min and x max must be numbers.")
    if high <= low:
        raise ValueError("x max must be bigger than x min.")

    xs = np.linspace(low, high, 800)
    series = []
    empty = []
    for text in formulas:
        if str(text).strip() == "":
            continue
        f = create_math_function(text)
        ys = np.empty(len(xs), dtype=float)
        with np.errstate(all="ignore"):
            for i, point in enumerate(xs):
                try:
                    y = float(f(float(point)))
                except (ZeroDivisionError, ValueError, OverflowError, TypeError):
                    y = np.nan
                if not math.isfinite(y) or abs(y) > 10000:
                    y = np.nan
                ys[i] = y
        if np.all(np.isnan(ys)):
            empty.append(text)
        series.append((text, ys))

    if len(series) == 0:
        raise ValueError("Type at least one formula.")

    text_color = "#e8eaf2" if dark else "#1c2333"
    grid_color = "#2c3243" if dark else "#dde1ec"
    axis_color = "#667085" if dark else "#9aa2b8"
    palette = (
        ["#818cf8", "#f87171", "#34d399", "#fbbf24", "#a78bfa"]
        if dark
        else ["#4f46e5", "#ef4444", "#10b981", "#f59e0b", "#8b5cf6"]
    )

    fig = Figure(figsize=(8, 4.4), dpi=130)
    FigureCanvasAgg(fig)
    fig.patch.set_alpha(0.0)

    ax = fig.add_subplot(111)
    ax.patch.set_alpha(0.0)
    ax.grid(True, linestyle="--", linewidth=0.6, color=grid_color, alpha=0.85, zorder=0)
    ax.axhline(0, color=axis_color, linewidth=0.9, zorder=1)
    ax.axvline(0, color=axis_color, linewidth=0.9, zorder=1)

    for idx, (name, ys) in enumerate(series):
        color = palette[idx % len(palette)]
        ax.plot(xs, ys, linewidth=2.0, color=color, label="y = " + name, zorder=2)

    ax.set_xlim(low, high)
    ax.set_xlabel("x", color=text_color)
    ax.set_ylabel("y", color=text_color)
    ax.tick_params(colors=text_color)
    for spine in ax.spines.values():
        spine.set_color(grid_color)

    ax.legend(
        loc="upper center",
        bbox_to_anchor=(0.5, 1.14),
        ncol=min(len(series), 3),
        frameon=False,
        labelcolor=text_color,
    )
    fig.tight_layout()

    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=130, transparent=True, bbox_inches="tight")
    encoded = base64.b64encode(buf.getvalue()).decode("ascii")
    return {"image": "data:image/png;base64," + encoded, "empty": empty}

def calculate(expression, degrees):
    expr = read_expression(expression, degrees)
    if expr.free_symbols:
        names = ", ".join(sorted(str(s) for s in expr.free_symbols))
        raise ValueError("This calculator cannot use the symbol: " + names)
    if expr.is_Integer:
        return str(expr)
    try:
        value = complex(expr.evalf())
    except Exception:
        raise ValueError("Cannot calculate that expression.")
    if math.isnan(value.real) or math.isinf(value.real):
        raise ValueError("The result is undefined or too large.")
    if abs(value.imag) > 1e-12:
        raise ValueError("The result is not a real number.")
    return show(value.real)

def read_list(text):
    items = []
    for part in str(text).split(","):
        part = part.strip()
        if part == "":
            raise ValueError("Separate the numbers with commas, with none missing.")
        items.append(part)
    return items

def find_gcd_lcm(numbers):
    numbers = read_list(numbers)
    whole_numbers = []
    for item in numbers:
        try:
            whole_numbers.append(abs(int(item)))
        except ValueError:
            raise ValueError("Enter whole numbers only.")
    if len(whole_numbers) < 2:
        raise ValueError("Enter at least two numbers.")
    if 0 in whole_numbers:
        raise ValueError("Numbers cannot be 0.")
    gcd = math.gcd(*whole_numbers)
    lcm = math.lcm(*whole_numbers)
    text = "GCD = " + str(gcd) + "\nLCM = " + str(lcm)
    if len(whole_numbers) == 2:
        a = max(whole_numbers)
        b = min(whole_numbers)
        text += "\n\nEuclidean algorithm:"
        while b:
            text += "\n" + str(a) + " = " + str(a // b) + " × " + str(b) + " + " + str(a % b)
            a, b = b, a % b
    return text

def factorize(number):
    try:
        n = int(str(number).strip())
    except ValueError:
        raise ValueError("Enter a whole number from 2 to 1,000,000,000,000.")
    if n < 2 or n > 10 ** 12:
        raise ValueError("Enter a whole number from 2 to 1,000,000,000,000.")
    factors = sp.factorint(n)
    parts = []
    for prime, power in factors.items():
        if power == 1:
            parts.append(str(prime))
        else:
            parts.append(str(prime) + "^" + str(power))
    if sp.isprime(n):
        first_line = str(n) + " is prime."
    else:
        first_line = str(n) + " is not prime."
    return first_line + "\nPrime factorization: " + " × ".join(parts)

def solve_quadratic(a, b, c):
    try:
        a = float(a)
        b = float(b)
        c = float(c)
    except (TypeError, ValueError):
        raise ValueError("a, b and c must be numbers.")
    if not (math.isfinite(a) and math.isfinite(b) and math.isfinite(c)):
        raise ValueError("a, b and c must be numbers.")
    if a == 0:
        raise ValueError("a cannot be 0 in a quadratic equation.")
    d = b * b - 4 * a * c
    vertex_x = -b / (2 * a)
    vertex_y = a * vertex_x ** 2 + b * vertex_x + c
    text = "Discriminant D = b² − 4ac = " + show(d) + "\n"
    if d > 0:
        root1 = (-b + math.sqrt(d)) / (2 * a)
        root2 = (-b - math.sqrt(d)) / (2 * a)
        text += "Two real roots: x = " + show(root1) + " and x = " + show(root2)
    elif d == 0:
        text += "One repeated root: x = " + show(vertex_x)
    else:
        part = abs(math.sqrt(-d) / (2 * a))
        text += "Complex roots: x = " + show(vertex_x) + " ± " + show(part) + "i"
    text += "\nVertex: (" + show(vertex_x) + ", " + show(vertex_y) + ")"
    return text

def simplify_fraction(top, bottom):
    try:
        top = int(str(top).strip())
        bottom = int(str(bottom).strip())
    except ValueError:
        raise ValueError("Enter whole numbers only.")
    if bottom == 0:
        raise ValueError("The bottom number cannot be 0.")
    if bottom < 0:
        top = -top
        bottom = -bottom
    gcd = math.gcd(top, bottom)
    small_top = top // gcd
    small_bottom = bottom // gcd
    value = top / bottom
    text = "Simplified: " + str(small_top) + "/" + str(small_bottom) + "  (divided by GCD " + str(gcd) + ")"
    text += "\nDecimal: " + show(value)
    text += "\nPercent: " + show(value * 100) + "%"
    if abs(small_top) > small_bottom and small_bottom > 1:
        whole = abs(small_top) // small_bottom
        rest = abs(small_top) % small_bottom
        sign = "-" if small_top < 0 else ""
        text += "\nMixed number: " + sign + str(whole) + " " + str(rest) + "/" + str(small_bottom)
    return text

def get_stats(numbers):
    items = read_list(numbers)
    values = []
    for item in items:
        try:
            number = float(item)
        except ValueError:
            raise ValueError("Enter numbers only.")
        if not math.isfinite(number):
            raise ValueError("Enter numbers only.")
        values.append(number)
    count = len(values)
    total = sum(values)
    mean = total / count
    sorted_values = sorted(values)
    middle = count // 2
    if count % 2 == 1:
        median = sorted_values[middle]
    else:
        median = (sorted_values[middle - 1] + sorted_values[middle]) / 2
    counts = {}
    for number in values:
        counts[number] = counts.get(number, 0) + 1
    most = max(counts.values())
    if most == 1:
        mode = "none"
    else:
        modes = sorted(number for number in counts if counts[number] == most)
        mode = ", ".join(show(number) for number in modes)
    squares = 0
    for number in values:
        squares += (number - mean) ** 2
    lines = [
        "Count: " + str(count),
        "Sum: " + show(total),
        "Mean: " + show(mean),
        "Median: " + show(median),
        "Mode: " + mode,
        "Min / Max: " + show(sorted_values[0]) + " / " + show(sorted_values[-1]),
        "Range: " + show(sorted_values[-1] - sorted_values[0]),
        "Std deviation (population): " + show(math.sqrt(squares / count)),
    ]
    if count > 1:
        lines.append("Std deviation (sample): " + show(math.sqrt(squares / (count - 1))))
    return "\n".join(lines)


def convert_base(value, base):
    try:
        base = int(base)
    except (TypeError, ValueError):
        raise ValueError("The base must be 2, 8, 10 or 16.")
    if base not in (2, 8, 10, 16):
        raise ValueError("The base must be 2, 8, 10 or 16.")
    text = str(value).strip().upper()
    negative = text.startswith("-")
    digits = text[1:] if negative else text
    if digits == "":
        raise ValueError("Enter a number.")
    if len(digits) > 50:
        raise ValueError("The number is too long.")
    allowed = "0123456789ABCDEF"[:base]
    for letter in digits:
        if letter not in allowed:
            raise ValueError("That is not a valid base-" + str(base) + " number.")
    number = int(digits, base)
    if negative:
        number = -number
    return (
        "Decimal: " + str(number)
        + "\nBinary: " + format(number, "b")
        + "\nOctal: " + format(number, "o")
        + "\nHex: " + format(number, "X")
    )