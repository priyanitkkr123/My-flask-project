from flask import Flask, request, render_template_string
import matplotlib
matplotlib.use('Agg')  # For headless environments (no GUI)
import matplotlib.pyplot as plt
import io, base64

app = Flask(__name__)

# dictionary of formulas
FORMULAS = {
    "1": ("a + b + c + d", lambda a, b, c, d: a + b + c + d),
    "2": ("a * b * c * d", lambda a, b, c, d: a * b * c * d),
    "3": ("(a + b) * (c - d)", lambda a, b, c, d: (a + b) * (c - d)),
    "4": ("a² + b² + c² + d²", lambda a, b, c, d: a**2 + b**2 + c**2 + d**2),
    "5": ("(a / (b+1)) + (c / (d+1))", lambda a, b, c, d: (a/(b+1)) + (c/(d+1))),
    "6": ("(a+b+c)/d", lambda a, b, c, d: (a+b+c)/d if d != 0 else "undefined"),
    "7": ("max(a,b,c,d)", lambda a, b, c, d: max(a, b, c, d)),
    "8": ("min(a,b,c,d)", lambda a, b, c, d: min(a, b, c, d)),
    "9": ("a*b + c*d", lambda a, b, c, d: (a*b) + (c*d)),
    "10": ("(a+b+c+d)/4 (Average)", lambda a, b, c, d: (a+b+c+d)/4),
}

# HTML Template
html = """
<!doctype html>
<html>
  <head>
    <title>Math Formulas with Graphs 🎉</title>
    <style>
      body { font-family: Arial, sans-serif; text-align: center; }
      .celebration {
        font-size: 22px;
        color: #ff6600;
        margin-top: 20px;
        animation: sparkle 1s infinite alternate;
      }
      @keyframes sparkle {
        from { text-shadow: 0 0 5px gold; }
        to { text-shadow: 0 0 15px deeppink; }
      }
    </style>
  </head>
  <body>
    <h2>Enter 4 numbers</h2>
    <form method="post">
      <input type="number" name="a" placeholder="Enter number a" required><br><br>
      <input type="number" name="b" placeholder="Enter number b" required><br><br>
      <input type="number" name="c" placeholder="Enter number c" required><br><br>
      <input type="number" name="d" placeholder="Enter number d" required><br><br>
      
      <label for="formula">Choose a formula:</label><br>
      <select name="formula" required>
        {% for key, (desc, _) in formulas.items() %}
          <option value="{{ key }}">{{ key }}. {{ desc }}</option>
        {% endfor %}
      </select><br><br>
      
      <button type="submit">Calculate</button>
    </form>

    {% if selected_formula %}
      <h3>Formula Chosen: {{ selected_formula }}</h3>
      <h3>Result: {{ result }}</h3>

      <div class="celebration">✨ Congratulations! 🎉 Calculation Complete! ✨</div>

      <h3>Graphs:</h3>
      <p><b>Bar Chart (a, b, c, d)</b></p>
      <img src="data:image/png;base64,{{ bar_chart }}" width="400"><br><br>
      
      <p><b>Line Chart (a → b → c → d)</b></p>
      <img src="data:image/png;base64,{{ line_chart }}" width="400">
    {% endif %}
  </body>
</html>
"""

def create_graphs(a, b, c, d):
    labels = ['a', 'b', 'c', 'd']
    values = [a, b, c, d]

    # --- Bar Chart ---
    plt.figure()
    plt.bar(labels, values)
    plt.title("Bar Chart of a, b, c, d")
    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    buf.seek(0)
    bar_chart = base64.b64encode(buf.read()).decode("utf-8")
    buf.close()
    plt.close()

    # --- Line Chart ---
    plt.figure()
    plt.plot(labels, values, marker="o")
    plt.title("Line Chart of a, b, c, d")
    buf = io.BytesIO()
    plt.savefig(buf, format="png")
    buf.seek(0)
    line_chart = base64.b64encode(buf.read()).decode("utf-8")
    buf.close()
    plt.close()

    return bar_chart, line_chart


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    selected_formula = None
    bar_chart = line_chart = None

    if request.method == "POST":
        a = float(request.form["a"])
        b = float(request.form["b"])
        c = float(request.form["c"])
        d = float(request.form["d"])
        formula_key = request.form["formula"]

        selected_formula, func = FORMULAS[formula_key]
        result = func(a, b, c, d)

        # generate graphs
        bar_chart, line_chart = create_graphs(a, b, c, d)

    return render_template_string(
        html,
        formulas=FORMULAS,
        result=result,
        selected_formula=selected_formula,
        bar_chart=bar_chart,
        line_chart=line_chart
    )

if __name__ == "__main__":
    app.run(debug=True)