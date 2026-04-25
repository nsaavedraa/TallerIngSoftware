import html as html_lib
import os
import httpx
from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse

app = FastAPI(title="Frontend Calculator", version="1.0.0")

API_URL = os.getenv("API_URL", "http://api:8000")
MAX_INPUT_LENGTH = 500

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Calculadora</title>
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
      background: #f0f2f5;
      min-height: 100vh;
      display: flex;
      align-items: center;
      justify-content: center;
    }}
    .card {{
      background: white;
      border-radius: 16px;
      box-shadow: 0 4px 24px rgba(0,0,0,0.10);
      padding: 36px 40px;
      width: 100%;
      max-width: 420px;
    }}
    h1 {{
      font-size: 22px;
      font-weight: 600;
      color: #111;
      margin-bottom: 4px;
    }}
    .subtitle {{
      font-size: 13px;
      color: #888;
      margin-bottom: 28px;
    }}
    label {{
      display: block;
      font-size: 13px;
      font-weight: 500;
      color: #444;
      margin-bottom: 6px;
    }}
    input[type=text] {{
      width: 100%;
      padding: 12px 14px;
      font-size: 16px;
      border: 1.5px solid #ddd;
      border-radius: 10px;
      outline: none;
      transition: border-color .2s;
      font-family: 'Courier New', monospace;
      color: #111;
    }}
    input[type=text]:focus {{ border-color: #6c63ff; }}
    .hint {{ font-size: 11px; color: #aaa; margin-top: 5px; }}

    .keypad {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 8px;
      margin: 18px 0;
    }}
    .key {{
      padding: 14px 0;
      font-size: 16px;
      font-weight: 500;
      border: 1.5px solid #e8e8e8;
      border-radius: 10px;
      background: #fafafa;
      cursor: pointer;
      transition: background .15s, transform .1s;
      color: #222;
    }}
    .key:hover {{ background: #f0eeff; border-color: #b0a8ff; }}
    .key:active {{ transform: scale(.95); }}
    .key.op  {{ color: #6c63ff; font-size: 20px; font-weight: 700; }}
    .key.del {{ background: #fff0f0; border-color: #ffd0d0; color: #e05; }}
    .key.del:hover {{ background: #ffe0e0; }}

    button[type=submit] {{
      width: 100%;
      padding: 14px;
      font-size: 16px;
      font-weight: 600;
      background: #6c63ff;
      color: white;
      border: none;
      border-radius: 10px;
      cursor: pointer;
      transition: background .2s;
      margin-top: 4px;
    }}
    button[type=submit]:hover {{ background: #5a52e0; }}

    .result-box {{
      margin-top: 22px;
      padding: 18px 20px;
      border-radius: 12px;
      background: #f4f2ff;
      border: 1.5px solid #d6d0ff;
    }}
    .result-box.error {{
      background: #fff2f2;
      border-color: #ffc0c0;
    }}
    .result-label {{ font-size: 12px; color: #888; margin-bottom: 4px; }}
    .result-value {{
      font-size: 32px;
      font-weight: 700;
      color: #6c63ff;
    }}
    .result-box.error .result-value {{ font-size: 14px; color: #c00; font-weight: 500; }}
    .result-expr {{ font-size: 13px; color: #aaa; margin-top: 4px; font-family: monospace; }}
  </style>
</head>
<body>
<div class="card">
  <h1>Calculadora</h1>
  <p class="subtitle">Suma números separados por <strong>+</strong></p>

  <form method="post" action="/" id="calc-form">
    <label for="dato">Expresión</label>
    <input type="text" id="dato" name="dato" placeholder="10+20+5" value="{dato}" autocomplete="off" autofocus maxlength="{max_length}">
    <p class="hint">Ejemplo: 1+2+3 &nbsp;·&nbsp; 100+50.5+0.5</p>

    <div class="keypad">
      <button type="button" class="key" onclick="append('7')">7</button>
      <button type="button" class="key" onclick="append('8')">8</button>
      <button type="button" class="key" onclick="append('9')">9</button>
      <button type="button" class="key del" onclick="del()">&#x232B;</button>
      <button type="button" class="key" onclick="append('4')">4</button>
      <button type="button" class="key" onclick="append('5')">5</button>
      <button type="button" class="key" onclick="append('6')">6</button>
      <button type="button" class="key op" onclick="append('+')">+</button>
      <button type="button" class="key" onclick="append('1')">1</button>
      <button type="button" class="key" onclick="append('2')">2</button>
      <button type="button" class="key" onclick="append('3')">3</button>
      <button type="button" class="key op" onclick="append('.')">.</button>
      <button type="button" class="key" onclick="append('0')" style="grid-column:span 2">0</button>
      <button type="button" class="key del" onclick="clear_all()" style="grid-column:span 2">C</button>
    </div>

    <button type="submit">= Calcular</button>
  </form>

  {result_html}
</div>
<script>
  const inp = document.getElementById('dato');
  function append(v) {{ inp.value += v; inp.focus(); }}
  function del() {{ inp.value = inp.value.slice(0, -1); inp.focus(); }}
  function clear_all() {{ inp.value = ''; inp.focus(); }}
</script>
</body>
</html>"""


def render(dato: str = "", result_html: str = "") -> str:
    return HTML_TEMPLATE.format(
        dato=html_lib.escape(dato, quote=True),
        result_html=result_html,
        max_length=MAX_INPUT_LENGTH,
    )


def error_box(mensaje: str) -> str:
    return f"""
    <div class="result-box error">
      <p class="result-label">Error</p>
      <p class="result-value">{html_lib.escape(mensaje)}</p>
    </div>"""


@app.get("/", response_class=HTMLResponse)
async def index():
    return render()


@app.get("/health")
def health():
    return {"status": "ok", "service": "frontend"}


@app.post("/", response_class=HTMLResponse)
async def calcular(request: Request, dato: str = Form(default="")):
    dato = dato.strip()

    if not dato:
        return render(dato, error_box("La expresión no puede estar vacía"))

    if len(dato) > MAX_INPUT_LENGTH:
        return render(dato, error_box(f"La expresión no puede superar {MAX_INPUT_LENGTH} caracteres"))

    async with httpx.AsyncClient(timeout=10.0) as client:
        try:
            response = await client.post(
                f"{API_URL}/sumar",
                json={"dato": dato},
            )
            if response.status_code == 200:
                data = response.json()
                numeros_str = " + ".join(str(n) for n in data["numeros"])
                result_html = f"""
                <div class="result-box">
                  <p class="result-label">Resultado</p>
                  <p class="result-value">{data['resultado']:g}</p>
                  <p class="result-expr">{html_lib.escape(numeros_str)} = {data['resultado']:g}</p>
                </div>"""
            else:
                try:
                    detail = response.json().get("detail", "Error desconocido")
                except Exception:
                    detail = "Error al procesar la respuesta del servidor"
                result_html = error_box(str(detail))
        except httpx.TimeoutException:
            result_html = error_box("El servicio tardó demasiado en responder")
        except httpx.RequestError:
            result_html = error_box("No se pudo conectar con el servicio API")

    return render(dato, result_html)
