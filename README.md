# Math Lab — Interactive Student Learning Studio

An interactive web application for school and university students featuring **9 math modules**: a multi-function graph plotter, scientific calculator, number theory & algebra tools, descriptive statistics, base converter, and a tool-using **AI Math Tutor** powered by Google Gemini and SymPy.

---

## Demo Screenshots

| | |
| :---: | :---: |
| ![Math Lab Demo 1](docs/img1.png) | ![Math Lab Demo 2](docs/img2.png) |
| ![Math Lab Demo 3](docs/img3.png) | ![Math Lab Demo 4](docs/img4.png) |

---

## Features

### 9 Interactive Learning Modules
1. **Function Graph Plotter (`/api/graph`)**
   - Plot and compare up to **3 functions** ($y_1, y_2, y_3$) on the same coordinate plane over a custom $[x_{\min}, x_{\max}]$ range.
   - Supports `sin`, `cos`, `tan`, `asin`, `acos`, `atan`, `sqrt`, `log`, `ln`, `abs`, `pi`, `e`, implicit multiplication (e.g. `2x`), and `^` exponents.
   - Renders crisp, theme-aware Matplotlib PNG graphs with gridlines, axes, and legends.
2. **Scientific Calculator (`/api/calc`)**
   - Evaluates arithmetic, powers, roots, logarithms (`log` base 10 and natural `ln`), factorials (`!`), modulo (`mod` / `%`), constants (`pi`, `e`), and trigonometry.
   - Toggle between **DEG** (Degrees) and **RAD** (Radians), with a live calculation history list.
3. **GCD & LCM Explorer (`/api/gcd`)**
   - Finds the Greatest Common Divisor and Least Common Multiple for two or more whole numbers.
   - Displays **step-by-step Euclidean algorithm** division lines when two numbers are entered.
4. **Prime Check & Factorization (`/api/prime`)**
   - Tests primality and decomposes any integer from `2` up to `1,000,000,000,000` ($10^{12}$) into its prime power factorization.
5. **Quadratic Equation Solver (`/api/quad`)**
   - Solves $ax^2 + bx + c = 0$ ($a \neq 0$), computes the discriminant $D = b^2 - 4ac$, finds real, repeated, or complex conjugate roots, and identifies the parabola's vertex.
6. **Fraction Simplifier (`/api/frac`)**
   - Reduces fractions to lowest terms via GCD and converts them into decimal, percentage, and mixed-number forms.
7. **Statistics Calculator (`/api/stats`)**
   - Computes count, sum, mean, median, mode, min/max, range, population standard deviation, and sample standard deviation.
8. **Number Base Converter (`/api/base`)**
   - Converts integers between **Decimal (Base 10)**, **Binary (Base 2)**, **Octal (Base 8)**, and **Hexadecimal (Base 16)**.
9. **AI Math Tutor (`/api/chat`)**
   - Guided, step-by-step tutoring powered by Google Gemini (`google-genai`).
   - Uses SymPy-backed function calling (`evaluate`, `solve_equation`, `differentiate`, `integrate`, `simplify`) for accurate symbolic math instead of mental approximations.
   - Can trigger `plot_function` to prefill the Graph Plotter and provide a one-click **Open graph** button directly in the chat.
   - Renders mathematical notation cleanly with **KaTeX**.

### Additional Studio Features
- **Light & Dark Theme Toggle**: Adapts to your system theme (`prefers-color-scheme`) or manual toggle (saved in `localStorage`) and automatically updates graph colors.
- **Context-Aware Math Keypad (`⌨ Math Keys`)**: Built-in virtual keypad with scientific functions, numeric pad, cursor navigation (`◀`, `▶`), bracket-aware backspace, and hexadecimal keys (`A`–`F`) for base conversion. Automatically opens on touch devices.
- **Worked Example Chips & Study Tips**: One-click preset examples and KaTeX-rendered key concept cards in every module.
- **Responsive Design**: Desktop sidebar navigation that collapses into a scrollable horizontal module bar on mobile and tablet screens.

---

## Tech Stack

- **Backend**: Python, Flask, SymPy, NumPy, SciPy, Matplotlib, `python-dotenv`, `google-genai`
- **Frontend**: HTML5, CSS3, Vanilla JavaScript, KaTeX (CDN), Google Fonts (`Inter`, `JetBrains Mono`)

---

## Project Structure

```text
Math/
├── app.py                  # Flask server, API routes, and Gemini tool-calling loop
├── core/
│   ├── calc.py             # Math evaluation, Matplotlib plotting, and module calculations
│   └── math_tools.py       # SymPy-backed tool definitions and runner for the AI tutor
├── docs/                   # Demo screenshots (img1.png - img4.png)
├── static/
│   ├── css/style.css       # Light/dark theme styles and responsive layout
│   └── js/main.js          # Tab switching, API calls, virtual math keypad, and AI chat UI
├── templates/
│   └── index.html          # Main 9-module application interface
├── .env                    # Environment variables (API key & model config)
├── requirements.txt        # Python dependencies
└── README.md
```

---

## Getting Started

### Prerequisites
- **Python 3.10+** installed on your machine
- A **Google Gemini API key** (required only for the **AI Math Tutor** module; all 8 offline math tools work without an API key)

### 1. Clone or Open the Project
```bash
git clone <your-repository-url>
cd Math
```

### 2. Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Windows (Command Prompt):**
```cmd
python -m venv .venv
.venv\Scripts\activate.bat
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
Create (or edit) the `.env` file in the project root directory:

```env
GEMINI_API_KEY=your_gemini_api_key_here
# Optional: override the default model (defaults to gemini-3.5-flash)
GEMINI_MODEL=gemini-3.5-flash
```

### 5. Run the Application
```bash
python app.py
```

By default, Flask starts in debug mode at:
```text
http://127.0.0.1:5000
```

Open that URL in your browser to start using **Math Lab**.
