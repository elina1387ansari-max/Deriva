
from flask import Flask, request, jsonify, send_from_directory
from sympy import (
    symbols, diff, latex, sympify, sin, cos, tan,
    cot, sec, csc, exp, log, sqrt, pi, E
)
from sympy.core.add import Add
from sympy.parsing.sympy_parser import (
    parse_expr,
    standard_transformations,
    implicit_multiplication_application,
    convert_xor
)
import re

app = Flask(__name__, static_folder=".")

x = symbols("x")

ALLOWED = {
    "x": x,
    "sin": sin,
    "cos": cos,
    "tan": tan,
    "cot": cot,
    "sec": sec,
    "csc": csc,
    "exp": exp,
    "log": log,
    "sqrt": sqrt,
    "pi": pi,
    "E": E
}

TRANSFORMATIONS = standard_transformations + (
    implicit_multiplication_application,
    convert_xor
)


def explain_term(term):
    derivative = diff(term, x)

    if not term.has(x):
        return {
            "description": "مشتق عدد ثابت صفر است.",
            "formula": latex(term),
            "result": latex(derivative)
        }

    if term.is_Pow and term.base == x:
        power = term.exp
        return {
            "description": "از قانون مشتق توان استفاده می‌کنیم.",
            "formula": latex(term),
            "result": latex(derivative)
        }

    if term.is_Mul:
        return {
            "description": "ضریب ثابت را نگه می‌داریم و از قانون مشتق استفاده می‌کنیم.",
            "formula": latex(term),
            "result": latex(derivative)
        }

    if term.func in (sin, cos, tan, log, exp):
        return {
            "description": "از قانون مشتق تابع و در صورت نیاز قانون زنجیره‌ای استفاده می‌کنیم.",
            "formula": latex(term),
            "result": latex(derivative)
        }

    return {
        "description": "مشتق این عبارت را با قواعد مشتق‌گیری محاسبه می‌کنیم.",
        "formula": latex(term),
        "result": latex(derivative)
    }


@app.route("/")
def home():
    return send_from_directory(".", "index.html")


@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(".", filename)


@app.route("/solve", methods=["POST"])
def solve():
    try:
        data = request.get_json()
        expression = data.get("expression", "").strip()

        if not expression:
            return jsonify({"error": "لطفاً یک عبارت ریاضی وارد کنید."}), 400

        if len(expression) > 200:
            return jsonify({"error": "عبارت واردشده بیش از حد طولانی است."}), 400

        # فقط کاراکترهای مجاز ریاضی
        if not re.fullmatch(r"[a-zA-Z0-9+\-*/^().,\s]+", expression):
            return jsonify({"error": "عبارت شامل کاراکتر غیرمجاز است."}), 400

        # بررسی نام توابع و متغیرها
        names = re.findall(r"[a-zA-Z]+", expression)
        for name in names:
            if name not in ALLOWED:
                return jsonify({"error": f"متغیر یا تابع ناشناخته: {name}"}), 400

        expr = parse_expr(
            expression,
            local_dict=ALLOWED,
            transformations=TRANSFORMATIONS
        )

        derivative = diff(expr, x)

        terms = list(expr.args) if isinstance(expr, Add) else [expr]

        steps = []

        for term in terms:
            item = explain_term(term)
            steps.append(item)

        return jsonify({
            "original": latex(expr),
            "derivative": latex(derivative),
            "steps": steps
        })

    except Exception:
        return jsonify({
            "error": "عبارت ریاضی معتبر نیست. لطفاً ورودی را بررسی کنید."
        }), 400


if __name__ == "__main__":
    app.run(debug=False, port=5000, use_reloader=False)
    