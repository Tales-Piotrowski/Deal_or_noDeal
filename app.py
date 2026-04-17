from flask import Flask, render_template, session, redirect, url_for
import random

app = Flask(__name__)
app.secret_key = "segredo"

# ------------------------
# DADOS POR POSIÇÃO
# ------------------------
jogadores_por_posicao = {
    "goleiro": [
        {"nome": "Alisson", "posicao": "Goleiro", "rank": 1},
        {"nome": "Courtois", "posicao": "Goleiro", "rank": 2},
        {"nome": "Neuer", "posicao": "Goleiro", "rank": 3},
        {"nome": "Ter Stegen", "posicao": "Goleiro", "rank": 4},
        {"nome": "Ederson", "posicao": "Goleiro", "rank": 5},
        {"nome": "Oblak", "posicao": "Goleiro", "rank": 6},
        {"nome": "Donnarumma", "posicao": "Goleiro", "rank": 7},
        {"nome": "Maignan", "posicao": "Goleiro", "rank": 8},
        {"nome": "Onana", "posicao": "Goleiro", "rank": 9},
        {"nome": "Pickford", "posicao": "Goleiro", "rank": 10},
    ],
    "defensor": [
        {"nome": "Van Dijk", "posicao": "Defensor", "rank": 1},
        {"nome": "Rúben Dias", "posicao": "Defensor", "rank": 2},
        {"nome": "Marquinhos", "posicao": "Defensor", "rank": 3},
        {"nome": "Militão", "posicao": "Defensor", "rank": 4},
        {"nome": "Saliba", "posicao": "Defensor", "rank": 5},
        {"nome": "Bremer", "posicao": "Defensor", "rank": 6},
        {"nome": "Guehi", "posicao": "Defensor", "rank": 7},
        {"nome": "Léo Pereira", "posicao": "Defensor", "rank": 8},
        {"nome": "Maguire", "posicao": "Defensor", "rank": 9},
        {"nome": "Freytes", "posicao": "Defensor", "rank": 10},
    ],
    "lateral": [
        {"nome": "Van Dijk", "posicao": "Lateral", "rank": 1},
        {"nome": "Rúben Dias", "posicao": "Lateral", "rank": 2},
        {"nome": "Marquinhos", "posicao": "Lateral", "rank": 3},
        {"nome": "Militão", "posicao": "Lateral", "rank": 4},
        {"nome": "Saliba", "posicao": "Lateral", "rank": 5},
        {"nome": "Bremer", "posicao": "Lateral", "rank": 6},
        {"nome": "Guehi", "posicao": "Lateral", "rank": 7},
        {"nome": "Léo Pereira", "posicao": "Lateral", "rank": 8},
        {"nome": "Maguire", "posicao": "Lateral", "rank": 9},
        {"nome": "Freytes", "posicao": "Lateral", "rank": 10},
    ],
    "meio": [
        {"nome": "Van Dijk", "posicao": "Meio", "rank": 1},
        {"nome": "Rúben Dias", "posicao": "Meio", "rank": 2},
        {"nome": "Marquinhos", "posicao": "Meio", "rank": 3},
        {"nome": "Militão", "posicao": "Meio", "rank": 4},
        {"nome": "Saliba", "posicao": "Meio", "rank": 5},
        {"nome": "Bremer", "posicao": "Meio", "rank": 6},
        {"nome": "Guehi", "posicao": "Meio", "rank": 7},
        {"nome": "Léo Pereira", "posicao": "Meio", "rank": 8},
        {"nome": "Maguire", "posicao": "Meio", "rank": 9},
        {"nome": "Freytes", "posicao": "Meio", "rank": 10},
    ],
    "atacante": [
        {"nome": "Van Dijk", "posicao": "Atacante", "rank": 1},
        {"nome": "Rúben Dias", "posicao": "Atacante", "rank": 2},
        {"nome": "Marquinhos", "posicao": "Atacante", "rank": 3},
        {"nome": "Militão", "posicao": "Atacante", "rank": 4},
        {"nome": "Saliba", "posicao": "Atacante", "rank": 5},
        {"nome": "Bremer", "posicao": "Atacante", "rank": 6},
        {"nome": "Guehi", "posicao": "Atacante", "rank": 7},
        {"nome": "Léo Pereira", "posicao": "Atacante", "rank": 8},
        {"nome": "Maguire", "posicao": "Atacante", "rank": 9},
        {"nome": "Freytes", "posicao": "Atacante", "rank": 10},
    ]
}

jogadores_externos = {
    "goleiro": [
        {"nome": "Buffon", "rank": 1},
        {"nome": "Casillas", "rank": 2},
        {"nome": "Cech", "rank": 3},
        {"nome": "Kahn", "rank": 4},
        {"nome": "Dida", "rank": 5},
        {"nome": "Taffarel", "rank": 6},
        {"nome": "Barthez", "rank": 7},
        {"nome": "Seaman", "rank": 8},
        {"nome": "Chilavert", "rank": 9},
        {"nome": "Valdés", "rank": 10},
    ],
    "defensor": jogadores_por_posicao["defensor"],
    "lateral": jogadores_por_posicao["lateral"],
    "meio": jogadores_por_posicao["meio"],
    "atacante": jogadores_por_posicao["atacante"],
}

ordem_posicoes = ["goleiro", "defensor", "lateral", "meio", "atacante"]

# ------------------------
# LÓGICA
# ------------------------
def calcular_oferta():
    maletas = session.get("maletas", [])
    abertas = session.get("abertas", [])

    restantes = [
        m["rank"]
        for i, m in enumerate(maletas)
        if i not in abertas
    ]

    if not restantes:
        return None

    media = sum(restantes) / len(restantes)
    return round(media, 2)

import random

def gerar_oferta_jogador():
    fase = session.get("fase_global")
    media = calcular_oferta()

    if media is None:
        return None

    # tendência do banqueiro (sempre puxa pra baixo)
    ajuste = random.uniform(-2, 1)

    rank_base = media + ajuste

    # chance pequena de oferta muito boa (surpresa)
    if random.random() < 0.15:
        rank_base += random.uniform(1, 3)

    # limitar entre 1 e 10
    rank_base = max(1, min(10, rank_base))

    rank_alvo = round(rank_base)

    candidatos = jogadores_externos[fase]

    # pega 3 candidatos aleatórios (menos previsível)
    candidatos_reduzidos = random.sample(candidatos, min(3, len(candidatos)))

    jogador = min(candidatos_reduzidos, key=lambda j: abs(j["rank"] - rank_alvo))

    return jogador

# ------------------------
# ROTAS
# ------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/iniciar")
def iniciar():
    # só cria se não existir
    if "fase_global" not in session:
        session["fase_global"] = "goleiro"

    if "time" not in session:
        session["time"] = {
            "goleiro": None,
            "defensor": None,
            "lateral": None,
            "meio": None,
            "atacante": None
            }

    fase_global = session["fase_global"]

    jogadores = jogadores_por_posicao[fase_global].copy()
    random.shuffle(jogadores)

    session["maletas"] = jogadores
    session["escolhida"] = None
    session["abertas"] = []

    session["rodadas"] = [3, 3, 2] 
    session["rodada_idx"] = 0
    session["faltam_abrir"] = session["rodadas"][0]
    session["oferta_ativa"] = False
    session["fase"] = "escolha"
    session["oferta_final_feita"] = False

    return redirect(url_for("jogo"))


@app.route("/jogo")
def jogo():
    if "fase_global" not in session:
        return redirect(url_for("index"))
    maletas = session["maletas"]
    escolhida = session["escolhida"]
    abertas = session["abertas"]

    oferta = None
    final = False

    restantes = [
        i for i in range(len(maletas))
        if i not in abertas and i != escolhida
    ]

    if len(restantes) == 1:
    # ainda não fez a oferta final → faz agora
        if not session.get("oferta_final_feita"):
            session["oferta_ativa"] = True
        else:
            final = True

    if session.get("oferta_ativa"):
        if "oferta_atual" not in session:
            session["oferta_atual"] = gerar_oferta_jogador()

        oferta = session["oferta_atual"]

    # mensagens
    if session["fase"] == "escolha":
        mensagem = f"Escolha seu {session['fase_global']}"

    elif final:
        mensagem = "Decisão final!"

    elif session.get("oferta_ativa"):
        mensagem = "O banqueiro fez uma oferta!"

    else:
        mensagem = f"Abra {session['faltam_abrir']} maleta(s)"

    return render_template(
        "jogo.html",
        maletas=maletas,
        escolhida=escolhida,
        abertas=abertas,
        oferta=oferta,
        final=final,
        mensagem=mensagem
    )


@app.route("/escolher/<int:idx>")
def escolher(idx):
    session["escolhida"] = idx
    session["fase"] = "jogo"
    return redirect(url_for("jogo"))


@app.route("/abrir/<int:idx>")
def abrir(idx):
    if session.get("oferta_ativa") or session.get("fase") == "escolha":
        return redirect(url_for("jogo"))

    abertas = session["abertas"]

    if idx != session["escolhida"] and idx not in abertas:
        abertas.append(idx)
        session["abertas"] = abertas

        session["faltam_abrir"] -= 1

        if session["faltam_abrir"] == 0:
            session["oferta_ativa"] = True

    return redirect(url_for("jogo"))

@app.route("/nodeal")
def nodeal():
    session.pop("oferta_atual", None)
    # se já está no final, não avança rodada
    restantes = [
        i for i in range(len(session["maletas"]))
        if i not in session["abertas"] and i != session["escolhida"]
    ]

    if len(restantes) == 1:
        session["oferta_ativa"] = False
        session["oferta_final_feita"] = True
        return redirect(url_for("jogo"))

    session["oferta_ativa"] = False
    session["rodada_idx"] += 1

    if session["rodada_idx"] < len(session["rodadas"]):
        session["faltam_abrir"] = session["rodadas"][session["rodada_idx"]]

    return redirect(url_for("jogo"))

@app.route("/deal")
def deal():
    jogador = session.get("oferta_atual")

    # salva jogador final
    session["jogador_final"] = jogador

    return redirect(url_for("resultado"))

@app.route("/resultado")
def resultado():
    # verifica se veio do banco
    if "jogador_final" in session:
        jogador = session["jogador_final"]
    else:
        jogador = session["maletas"][session["escolhida"]]

    fase = session.get("fase_global")

    time = session.get("time", {})
    time[fase] = jogador
    session["time"] = time

    return render_template("resultado.html", jogador=jogador)

@app.route("/trocar")
def trocar():
    escolhida = session["escolhida"]
    abertas = session["abertas"]
    maletas = session["maletas"]

    restantes = [
        i for i in range(len(maletas))
        if i not in abertas and i != escolhida
    ]

    if restantes:
        session["escolhida"] = restantes[0]

    return redirect(url_for("resultado"))


@app.route("/proximo")
def proximo():
    session.pop("jogador_final", None)
    session.pop("oferta_atual", None)
    session.pop("oferta_final_feita", None)
    atual = session["fase_global"]
    idx = ordem_posicoes.index(atual)

    if idx + 1 < len(ordem_posicoes):
        session["fase_global"] = ordem_posicoes[idx + 1]
        return redirect(url_for("iniciar"))
    else:
        return redirect(url_for("time_final"))


@app.route("/time_final")
def time_final():
    return render_template("time_final.html", time=session["time"])

@app.route("/reset")
def reset():
    session.clear()
    return redirect(url_for("index"))


# ------------------------
# START
# ------------------------
if __name__ == "__main__":
    app.run(debug=True)