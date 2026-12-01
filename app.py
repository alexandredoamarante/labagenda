import os
from flask import Flask, render_template_string, request, redirect, url_for
from database import init_db
from forms import ReservaForm

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "labagenda-lirio-jacomel-dev")

init_db()

RESERVAS = [
    {"data": "2026-12-01", "horario": "Manhã (08:00 - 09:00)", "turma": "4º Ano A", "professor": "Prof.ª Mariana", "atividade": "Atividades de leitura e digitação"},
    {"data": "2026-12-01", "horario": "Tarde (14:00 - 15:00)", "turma": "5º Ano B", "professor": "Prof. Carlos", "atividade": "Pesquisa orientada"},
    {"data": "2026-12-02", "horario": "Manhã (08:00 - 09:00)", "turma": "3º Ano C", "professor": "Prof.ª Ana Paula", "atividade": "Jogos educativos"},
]

OCORRENCIAS = [
    {"maquina": "PC-04", "descricao": "Monitor sem sinal de vídeo HDMI", "status": "Em manutenção"},
    {"maquina": "PC-11", "descricao": "Teclado com teclas travando", "status": "Aberto"},
]

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>LabAgenda — Escola Municipal Lírio Jacomel</title>
  <style>
    :root {
      --bg: #f1f5f9;
      --card: #ffffff;
      --text: #0f172a;
      --muted: #475569;
      --primary: #0f4c81;
      --primary-hover: #0a365c;
      --border: #cbd5e1;
      --alert-bg: #fef2f2;
      --alert-text: #991b1b;
      --font-scale: 1;
    }
    body.alto-contraste {
      --bg: #000000;
      --card: #111111;
      --text: #ffffff;
      --muted: #e2e8f0;
      --primary: #ffd400;
      --primary-hover: #ffe45e;
      --border: #ffffff;
      --alert-bg: #2b0000;
      --alert-text: #ffcccc;
    }
    body.alto-contraste .topbar,
    body.alto-contraste button.btn-primary {
      color: #000000;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      font-size: calc(16px * var(--font-scale));
      background: var(--bg);
      color: var(--text);
    }
    .topbar {
      background: var(--primary);
      color: #ffffff;
      padding: 14px 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 12px;
    }
    .acessibilidade {
      display: flex;
      gap: 8px;
      align-items: center;
    }
    .acessibilidade button {
      padding: 6px 12px;
      border-radius: 6px;
      border: 1px solid currentColor;
      background: rgba(255,255,255,0.15);
      color: inherit;
      font-weight: 600;
      cursor: pointer;
    }
    .container {
      max-width: 1200px;
      margin: 24px auto;
      padding: 0 16px;
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(340px, 1fr));
      gap: 20px;
    }
    .card {
      background: var(--card);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 20px;
    }
    h2 { margin-top: 0; font-size: 1.25rem; }
    .campo { margin-bottom: 12px; }
    label { display: block; font-weight: 600; margin-bottom: 4px; }
    input, select, textarea {
      width: 100%;
      padding: 8px 10px;
      border-radius: 6px;
      border: 1px solid var(--border);
      background: var(--card);
      color: var(--text);
      font-size: inherit;
    }
    button.btn-primary {
      background: var(--primary);
      color: #ffffff;
      border: none;
      padding: 10px 16px;
      border-radius: 6px;
      font-weight: 600;
      cursor: pointer;
    }
    button.btn-primary:hover { background: var(--primary-hover); }
    .alerta {
      background: var(--alert-bg);
      color: var(--alert-text);
      border: 1px solid var(--alert-text);
      padding: 10px 12px;
      border-radius: 6px;
      margin-bottom: 14px;
      font-weight: 600;
    }
    table {
      width: 100%;
      border-collapse: collapse;
      margin-top: 14px;
      font-size: 0.92em;
    }
    th, td {
      border-bottom: 1px solid var(--border);
      padding: 8px;
      text-align: left;
    }
  </style>
</head>
<body>
  <header class="topbar" role="banner">
    <div><strong>LabAgenda</strong> — Laboratório de Informática | E.M. Lírio Jacomel (Pinhais/PR)</div>
    <div class="acessibilidade" aria-label="Controles de acessibilidade">
      <button type="button" id="btnContraste" aria-pressed="false">Alto Contraste</button>
      <button type="button" id="btnAumentar" aria-label="Aumentar tamanho da fonte">A+</button>
      <button type="button" id="btnDiminuir" aria-label="Diminuir tamanho da fonte">A-</button>
    </div>
  </header>

  <main class="container">
    <section class="card" aria-labelledby="titulo-agenda">
      <h2 id="titulo-agenda">Agendamento do Laboratório</h2>
      {% if erro_reserva %}
        <div class="alerta" role="alert">{{ erro_reserva }}</div>
      {% endif %}
      <form method="post" action="{{ url_for('index') }}">
        {{ form.hidden_tag() }}
        <div class="campo">
          <label for="data">Data da Aula</label>
          <input id="data" name="data" type="date" value="{{ data_padrao }}" required />
        </div>
        <div class="campo">
          <label for="horario">Turno / Horário</label>
          <select id="horario" name="horario">
            <option value="Manhã (08:00 - 09:00)">Manhã (08:00 - 09:00)</option>
            <option value="Manhã (09:00 - 10:00)">Manhã (09:00 - 10:00)</option>
            <option value="Tarde (14:00 - 15:00)">Tarde (14:00 - 15:00)</option>
            <option value="Tarde (15:00 - 16:00)">Tarde (15:00 - 16:00)</option>
          </select>
        </div>
        <div class="campo">
          <label for="turma">Turma</label>
          <input id="turma" name="turma" type="text" placeholder="Ex: 3º Ano C" required />
        </div>
        <div class="campo">
          <label for="professor">Professor(a)</label>
          <input id="professor" name="professor" type="text" placeholder="Ex: Prof.ª Ana Paula" required />
        </div>
        <div class="campo">
          <label for="atividade">Atividade Pedagógica</label>
          <input id="atividade" name="atividade" type="text" placeholder="Ex: Jogos Educativos / Leitura" />
        </div>
        <button class="btn-primary" type="submit" name="acao" value="reservar">Confirmar Reserva</button>
      </form>

      <h3>Horários Reservados</h3>
      <table>
        <thead>
          <tr><th>Data</th><th>Horário</th><th>Turma</th><th>Professor(a)</th></tr>
        </thead>
        <tbody>
          {% for r in reservas %}
          <tr>
            <td>{{ r.data }}</td>
            <td>{{ r.horario }}</td>
            <td>{{ r.turma }}</td>
            <td>{{ r.professor }}</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </section>

    <section class="card" aria-labelledby="titulo-ocorrencias">
      <h2 id="titulo-ocorrencias">Registro de Ocorrências (Computadores)</h2>
      <form method="post" action="{{ url_for('index') }}">
        <div class="campo">
          <label for="maquina">Identificação da Máquina</label>
          <input id="maquina" name="maquina" type="text" placeholder="Ex: PC-07" required />
        </div>
        <div class="campo">
          <label for="descricao">Descrição do Problema Técnico</label>
          <textarea id="descricao" name="descricao" rows="3" placeholder="Ex: Sem acesso à rede ou falha no mouse" required></textarea>
        </div>
        <button class="btn-primary" type="submit" name="acao" value="ocorrencia">Registrar Ocorrência</button>
      </form>

      <h3>Chamados Abertos</h3>
      <table>
        <thead>
          <tr><th>Máquina</th><th>Ocorrência</th><th>Status</th></tr>
        </thead>
        <tbody>
          {% for o in ocorrencias %}
          <tr>
            <td><strong>{{ o.maquina }}</strong></td>
            <td>{{ o.descricao }}</td>
            <td>{{ o.status }}</td>
          </tr>
          {% endfor %}
        </tbody>
      </table>
    </section>
  </main>

  <script>
    let escala = 1;
    const btnContraste = document.getElementById("btnContraste");
    const btnAumentar = document.getElementById("btnAumentar");
    const btnDiminuir = document.getElementById("btnDiminuir");

    btnContraste.addEventListener("click", () => {
      document.body.classList.toggle("alto-contraste");
      const ativo = document.body.classList.contains("alto-contraste");
      btnContraste.setAttribute("aria-pressed", String(ativo));
    });

    btnAumentar.addEventListener("click", () => {
      escala = Math.min(1.3, Number((escala + 0.1).toFixed(2)));
      document.documentElement.style.setProperty("--font-scale", escala);
    });

    btnDiminuir.addEventListener("click", () => {
      escala = Math.max(0.9, Number((escala - 0.1).toFixed(2)));
      document.documentElement.style.setProperty("--font-scale", escala);
    });
  </script>
</body>
</html>
"""

@app.route("/", methods=["GET", "POST"])
def index():
    form = ReservaForm()
    erro_reserva = None

    if request.method == "POST":
        acao = request.form.get("acao")
        if acao == "reservar":
            data = (request.form.get("data") or "").strip()
            horario = (request.form.get("horario") or "").strip()
            turma = (request.form.get("turma") or "").strip()
            professor = (request.form.get("professor") or "").strip()
            atividade = (request.form.get("atividade") or "").strip()

            conflito = any(r["data"] == data and r["horario"] == horario for r in RESERVAS)
            if conflito:
                erro_reserva = f"Conflito de horário: já existe reserva para {data} em {horario}."
            elif data and horario and turma and professor:
                RESERVAS.append({
                    "data": data,
                    "horario": horario,
                    "turma": turma,
                    "professor": professor,
                    "atividade": atividade or "Uso pedagógico",
                })
                return redirect(url_for("index"))
        elif acao == "ocorrencia":
            maquina = (request.form.get("maquina") or "").strip().upper()
            descricao = (request.form.get("descricao") or "").strip()
            if maquina and descricao:
                OCORRENCIAS.append({
                    "maquina": maquina,
                    "descricao": descricao,
                    "status": "Aberto",
                })
                return redirect(url_for("index"))

    return render_template_string(
        HTML_TEMPLATE,
        form=form,
        reservas=RESERVAS,
        ocorrencias=OCORRENCIAS,
        erro_reserva=erro_reserva,
        data_padrao="2026-12-02",
    )

if __name__ == "__main__":
    porta = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=porta, debug=False)
