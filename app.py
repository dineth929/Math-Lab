import os
from google import genai
from google.genai import types
from flask import Flask, jsonify, render_template, request
from dotenv import load_dotenv
from core.math_tools import TOOLS, run_tool
from core.calc import make_graph, calculate, find_gcd_lcm, factorize, solve_quadratic, simplify_fraction, get_stats, convert_base

load_dotenv()
app = Flask(__name__)
MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash")
MAX_TOOL_ROUNDS = 6

GEMINI_TOOLS = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name=tool["name"],
            description=tool["description"],
            parameters_json_schema=tool["input_schema"],
        )
        for tool in TOOLS
    ]
)

def get_client():
    return genai.Client()

SYSTEM = """You are a friendly math tutor inside a math website for school and
university students.
- For any calculation, solving, derivative, integral or simplification, ALWAYS use
  the provided tools instead of computing in your head, then explain the result.
- When a graph would help, call plot_function.
- Teach: give hints and step-by-step reasoning, and check understanding. If a
  student asks for a homework answer, guide them through it rather than only
  stating the final result.
- Match your level to the student (school vs university) based on how they write.
- Write math in LaTeX: $...$ inline and $$...$$ for display.
- Keep answers concise and age-appropriate."""


def clean_history(raw):
    messages = []
    for item in raw[-20:]:
        if item.get("role") in ("user", "assistant") and isinstance(item.get("content"), str):
            messages.append({"role": item["role"], "content": item["content"][:4000]})
    return messages


def answer(function, *args):
    try:
        return jsonify(result=function(*args))
    except Exception as error:
        return jsonify(error=str(error)), 400


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/graph")
def graph_route():
    data = request.get_json(silent=True) or {}
    return answer(
        make_graph,
        data.get("formulas", []),
        data.get("xmin"),
        data.get("xmax"),
        bool(data.get("dark", False)),
    )


@app.post("/api/calc")
def calc_route():
    data = request.get_json(silent=True) or {}
    return answer(calculate, data.get("expression", ""), data.get("degrees", True))


@app.post("/api/gcd")
def gcd_route():
    data = request.get_json(silent=True) or {}
    return answer(find_gcd_lcm, data.get("numbers", ""))


@app.post("/api/prime")
def prime_route():
    data = request.get_json(silent=True) or {}
    return answer(factorize, data.get("number"))


@app.post("/api/quad")
def quad_route():
    data = request.get_json(silent=True) or {}
    return answer(solve_quadratic, data.get("a"), data.get("b"), data.get("c"))


@app.post("/api/frac")
def frac_route():
    data = request.get_json(silent=True) or {}
    return answer(simplify_fraction, data.get("top"), data.get("bottom"))


@app.post("/api/stats")
def stats_route():
    data = request.get_json(silent=True) or {}
    return answer(get_stats, data.get("numbers", ""))


@app.post("/api/base")
def base_route():
    data = request.get_json(silent=True) or {}
    return answer(convert_base, data.get("value", ""), data.get("base", "10"))


@app.post("/api/chat")
def chat():
    messages = clean_history((request.get_json(silent=True) or {}).get("messages", []))
    if not messages or messages[-1]["role"] != "user":
        return jsonify(error="No question received."), 400

    try:
        client = get_client()
    except ValueError as error:
        return jsonify(error=str(error)), 500

    contents = [
        types.ModelContent(parts=[types.Part.from_text(text=item["content"])])
        if item["role"] == "assistant"
        else types.UserContent(parts=[types.Part.from_text(text=item["content"])])
        for item in messages
    ]
    config = types.GenerateContentConfig(
        system_instruction=SYSTEM,
        max_output_tokens=1500,
        tools=[GEMINI_TOOLS],
    )

    plots = []
    for _ in range(MAX_TOOL_ROUNDS):
        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=contents,
                config=config,
            )
        except Exception as error:
            return jsonify(error=str(error)), 502

        function_calls = response.function_calls
        if not function_calls:
            return jsonify(reply=response.text or "", plots=plots)

        if response.candidates and response.candidates[0].content:
            contents.append(response.candidates[0].content)

        tool_parts = []
        for call in function_calls:
            args = dict(call.args) if call.args else {}
            output = run_tool(call.name, args)
            if isinstance(output, dict) and "plot" in output:
                plots.append(output["plot"])
                output = "Graph will be shown to the student."
            tool_parts.append(
                types.Part.from_function_response(
                    name=call.name,
                    response={"result": str(output)},
                )
            )
        contents.append(types.UserContent(parts=tool_parts))

    return jsonify(reply="Sorry, that needed too many steps. Try a simpler question.",
                   plots=plots)


if __name__ == "__main__":
    app.run(debug=True)
