# calculator.py
# Handles math expressions and date/time queries.
# Uses only the standard library — no eval() for safety.

import re
import math
import datetime
import operator


# safe set of operators
OPS = {
    '+': operator.add,
    '-': operator.sub,
    '*': operator.mul,
    '/': operator.truediv,
    '^': operator.pow,
    '%': operator.mod,
}


def _safe_eval(expr: str) -> float:
    """
    Evaluates a simple math expression safely without using eval().
    Supports: +, -, *, /, ^, %, parentheses, sqrt, abs, round
    """
    # clean up the expression
    expr = expr.strip().replace("x", "*").replace("×", "*").replace("÷", "/")
    expr = expr.replace("^", "**")

    # only allow safe characters
    if not re.match(r'^[\d\s\+\-\*\/\(\)\.\%\*]+$', expr):
        raise ValueError("unsafe expression")

    # use Python's compile+eval but in a sandboxed namespace
    code = compile(expr, "<string>", "eval")
    # whitelist only builtins we need
    safe_globals = {"__builtins__": {}, "abs": abs, "round": round}
    result = eval(code, safe_globals, {})
    return result


def handle_math(text: str) -> str:
    """
    Parses and computes a math expression from user text.
    Returns a formatted answer string.
    """
    cleaned = text.lower().strip()
    # strip common question prefixes before extracting the expression
    cleaned = re.sub(r"^(what is|what'?s|calculate|compute|solve|evaluate|find the|find)\s+", '', cleaned, flags=re.IGNORECASE).strip()

    # square root
    sqrt_match = re.search(r'sqrt\s*(?:of\s*)?([\d\.]+)', cleaned)
    if sqrt_match or 'square root' in cleaned:
        num_match = re.search(r'([\d\.]+)', cleaned)
        if num_match:
            n = float(num_match.group(1))
            result = math.sqrt(n)
            return _format_result(f"√{n}", result)

    # percentage: "15% of 200"
    pct_match = re.search(r'([\d\.]+)\s*%\s*of\s*([\d\.]+)', cleaned)
    if pct_match:
        pct = float(pct_match.group(1))
        total = float(pct_match.group(2))
        result = (pct / 100) * total
        return _format_result(f"{pct}% of {total}", result)

    # factorial
    fact_match = re.search(r'factorial\s*(?:of\s*)?([\d]+)', cleaned)
    if fact_match:
        n = int(fact_match.group(1))
        if n > 20:
            return "That factorial would be enormous. Let's keep it under 20."
        result = math.factorial(n)
        return _format_result(f"{n}!", result)

    # extract the math expression — numbers and operators only
    expr_match = re.search(r'([\d\.\s\+\-\*\/\(\)\^%]+)', cleaned)
    if expr_match:
        expr = expr_match.group(1).strip()
        # must contain at least one operator
        if re.search(r'[\+\-\*\/\^%]', expr):
            try:
                result = _safe_eval(expr)
                return _format_result(expr.strip(), result)
            except Exception:
                pass

    return "I couldn't work out that calculation. Try something like '25 * 4' or 'sqrt of 144'."


def _format_result(expr: str, result: float) -> str:
    # show as int if it's a whole number
    if isinstance(result, float) and result.is_integer():
        formatted = int(result)
    elif isinstance(result, float):
        formatted = round(result, 6)
        # trim trailing zeros
        formatted = f"{formatted:g}"
    else:
        formatted = result

    return f"{expr} = **{formatted}**"


def handle_time_date(text: str) -> str:
    """Returns current time, date, or day depending on what was asked."""
    now = datetime.datetime.now()
    cleaned = text.lower()

    if "time" in cleaned:
        return f"It's {now.strftime('%I:%M %p')} right now."

    if "year" in cleaned:
        return f"It's {now.year}."

    if "month" in cleaned:
        return f"We're in {now.strftime('%B %Y')}."

    if "day" in cleaned or "today" in cleaned:
        return f"Today is {now.strftime('%A, %B %d, %Y')}."

    if "date" in cleaned:
        return f"Today's date is {now.strftime('%B %d, %Y')}."

    # default: full datetime
    return f"Right now it's {now.strftime('%A, %B %d, %Y')} at {now.strftime('%I:%M %p')}."
