from flask import Flask, render_template, session, redirect, url_for
import os
import random
from jogadores import (
    jogadores_por_posicao,
    jogadores_externos,
    ORDEM_POSICOES_5,
    ORDEM_POSICOES_11,
    NOMES_POSICOES,
    chaves_da_posicao,
)

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-secret-key")


# ------------------------
# AUXILIARES
# ------------------------
def get_ordem_atual():
    modo = session.get("modo", "5")
    return ORDEM_POSICOES_11 if modo == "11" else ORDEM_POSICOES_5


def sortear_jogadores_da_rodada(fase):
    """
    Seleciona 10 jogadores balanceados por tier (3 Alto, 4 Médio, 3 Baixo).
    No Modo 11, impede que o jogador escolhido em Zagueiro 1 apareça em Zagueiro 2.
    """
    modo = session.get("modo", "5")
    chaves = chaves_da_posicao(fase, modo)

    pool = []
    for c in chaves:
        pool.extend(jogadores_por_posicao.get(c, []))

    # Evita repetir o zagueiro já escolhido
    if fase == "zagueiro_2":
        zag1 = session.get("time", {}).get("zagueiro_1")
        if zag1:
            pool = [j for j in pool if j["nome"] != zag1["nome"]]

    altos = [j for j in pool if j["tier"] == "alto"]
    medios = [j for j in pool if j["tier"] == "medio"]
    baixos = [j for j in pool if j["tier"] == "baixo"]

    if len(altos) >= 3 and len(medios) >= 4 and len(baixos) >= 3:
        selecionados = (
            random.sample(altos, 3)
            + random.sample(medios, 4)
            + random.sample(baixos, 3)
        )
    else:
        selecionados = random.sample(pool, min(10, len(pool)))

    random.shuffle(selecionados)
    return selecionados


def calcular_oferta():
    """Calcula a média do overall das maletas ainda não abertas (inclui a escolhida)."""
    maletas = session.get("maletas", [])
    abertas = session.get("abertas", [])

    restantes = [
        m["overall"]
        for i, m in enumerate(maletas)
        if i not in abertas
    ]

    if not restantes:
        return None

    return sum(restantes) / len(restantes)


def gerar_oferta_jogador():
    """
    Gera uma oferta de jogador externo baseada na média de overall restante.
    """
    fase = session.get("fase_global")
    media = calcular_oferta()

    if media is None:
        return None

    # Banqueiro normalmente oferece um pouco abaixo da média real
    ajuste = random.uniform(-4, 1.5)
    overall_alvo = media + ajuste

    # 15% de chance de oferta generosa (surpresa)
    if random.random() < 0.15:
        overall_alvo += random.uniform(2, 5)

    overall_alvo = max(70, min(99, overall_alvo))

    modo = session.get("modo", "5")
    chaves = chaves_da_posicao(fase, modo)

    candidatos = []
    for c in chaves:
        candidatos.extend(jogadores_externos.get(c, []))

    # Evita oferecer na rodada de Zagueiro 2 o mesmo externo de Zagueiro 1
    if fase == "zagueiro_2":
        zag1 = session.get("time", {}).get("zagueiro_1")
        if zag1:
            filtrados = [j for j in candidatos if j["nome"] != zag1["nome"]]
            if filtrados:
                candidatos = filtrados

    proximos = [j for j in candidatos if abs(j["overall"] - overall_alvo) <= 3]

    if proximos:
        return random.choice(proximos)

    return min(candidatos, key=lambda j: abs(j["overall"] - overall_alvo))


# ------------------------
# ROTAS
# ------------------------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/comecar/<modo>")
def comecar(modo):
    if modo not in ("5", "11"):
        modo = "5"

    session.clear()
    session["modo"] = modo
    ordem = get_ordem_atual()
    session["fase_global"] = ordem[0]
    session["time"] = {pos: None for pos in ordem}
    session.modified = True
    return redirect(url_for("iniciar"))


@app.route("/iniciar")
def iniciar():
    ordem = get_ordem_atual()

    if "fase_global" not in session:
        session["fase_global"] = ordem[0]

    if "time" not in session:
        session["time"] = {pos: None for pos in ordem}

    fase_global = session["fase_global"]
    jogadores = sortear_jogadores_da_rodada(fase_global)

    session["maletas"] = jogadores
    session["escolhida"] = None
    session["abertas"] = []
    session["ultima_aberta"] = None
    session["mostrar_revelacao"] = False

    # 10 maletas: escolhe 1, sobram 9 -> abre 3, depois 3, depois 2 -> sobra 1 + a sua
    session["rodadas"] = [3, 3, 2]
    session["rodada_idx"] = 0
    session["faltam_abrir"] = session["rodadas"][0]
    session["oferta_ativa"] = False
    session["oferta_final_feita"] = False
    session["fase"] = "escolha"

    session.pop("oferta_atual", None)
    session.pop("jogador_final", None)
    session.pop("origem_escolha", None)
    session.modified = True

    return redirect(url_for("jogo"))


@app.route("/jogo")
def jogo():
    if "fase_global" not in session or "maletas" not in session:
        return redirect(url_for("index"))

    maletas = session["maletas"]
    escolhida = session["escolhida"]
    abertas = session["abertas"]
    fase_global = session["fase_global"]
    nome_posicao = NOMES_POSICOES.get(fase_global, fase_global.title())

    oferta = None
    final = False
    jogador_revelado = None

    restantes = [
        i for i in range(len(maletas))
        if i not in abertas and i != escolhida
    ]

    if session.get("mostrar_revelacao") and session.get("ultima_aberta") is not None:
        jogador_revelado = maletas[session["ultima_aberta"]]
    else:
        if len(restantes) == 1 and session.get("fase") == "jogo":
            if not session.get("oferta_final_feita"):
                session["oferta_ativa"] = True
            else:
                final = True

        if session.get("oferta_ativa"):
            if "oferta_atual" not in session:
                session["oferta_atual"] = gerar_oferta_jogador()
                session.modified = True
            oferta = session["oferta_atual"]

    # Mensagens da rodada
    if session["fase"] == "escolha":
        mensagem = f"Escolha a maleta do seu {nome_posicao}"
    elif jogador_revelado:
        mensagem = f"Maleta {session['ultima_aberta'] + 1} aberta!"
    elif final:
        mensagem = "Decisão final! Trocar ou manter sua maleta?"
    elif session.get("oferta_ativa"):
        mensagem = "📞 O banqueiro fez uma oferta!"
    else:
        mensagem = f"Abra {session['faltam_abrir']} maleta(s)"

    jogadores_por_tier = {"alto": [], "medio": [], "baixo": []}
    for i, m in enumerate(maletas):
        jogadores_por_tier[m["tier"]].append({
            "nome": m["nome"],
            "eliminado": i in abertas,
        })

    return render_template(
        "jogo.html",
        maletas=maletas,
        escolhida=escolhida,
        abertas=abertas,
        oferta=oferta,
        final=final,
        mensagem=mensagem,
        jogadores_por_tier=jogadores_por_tier,
        jogador_revelado=jogador_revelado,
        nome_posicao=nome_posicao,
    )


@app.route("/escolher/<int:idx>")
def escolher(idx):
    if session.get("fase") != "escolha" or "maletas" not in session:
        return redirect(url_for("jogo"))

    if 0 <= idx < len(session["maletas"]):
        session["escolhida"] = idx
        session["fase"] = "jogo"
        session.modified = True

    return redirect(url_for("jogo"))


@app.route("/abrir/<int:idx>")
def abrir(idx):
    if (
        session.get("oferta_ativa")
        or session.get("mostrar_revelacao")
        or session.get("fase") != "jogo"
        or "maletas" not in session
    ):
        return redirect(url_for("jogo"))

    if not (0 <= idx < len(session["maletas"])):
        return redirect(url_for("jogo"))

    abertas = session["abertas"]
    escolhida = session["escolhida"]

    restantes_antes = [
        i for i in range(len(session["maletas"]))
        if i not in abertas and i != escolhida
    ]

    if len(restantes_antes) <= 1:
        return redirect(url_for("jogo"))

    if idx != escolhida and idx not in abertas:
        abertas.append(idx)
        session["abertas"] = abertas
        session["ultima_aberta"] = idx
        session["faltam_abrir"] = max(0, session["faltam_abrir"] - 1)
        session["mostrar_revelacao"] = True
        session.modified = True

    return redirect(url_for("jogo"))


@app.route("/continuar_revelacao")
def continuar_revelacao():
    session["mostrar_revelacao"] = False

    if session.get("faltam_abrir", 0) == 0:
        session["oferta_ativa"] = True

    session.modified = True
    return redirect(url_for("jogo"))


@app.route("/nodeal")
def nodeal():
    if not session.get("oferta_ativa"):
        return redirect(url_for("jogo"))

    session.pop("oferta_atual", None)

    restantes = [
        i for i in range(len(session["maletas"]))
        if i not in session["abertas"] and i != session["escolhida"]
    ]

    if len(restantes) == 1:
        session["oferta_ativa"] = False
        session["oferta_final_feita"] = True
        session.modified = True
        return redirect(url_for("jogo"))

    session["oferta_ativa"] = False
    session["rodada_idx"] += 1

    if session["rodada_idx"] < len(session["rodadas"]):
        session["faltam_abrir"] = session["rodadas"][session["rodada_idx"]]

    session.modified = True
    return redirect(url_for("jogo"))


@app.route("/deal")
def deal():
    if not session.get("oferta_ativa") or "oferta_atual" not in session:
        return redirect(url_for("jogo"))

    session["jogador_final"] = session["oferta_atual"]
    session["origem_escolha"] = "banco"
    session.modified = True
    return redirect(url_for("resultado"))


@app.route("/trocar")
def trocar():
    escolhida = session.get("escolhida")
    abertas = session.get("abertas", [])
    maletas = session.get("maletas", [])

    restantes = [
        i for i in range(len(maletas))
        if i not in abertas and i != escolhida
    ]

    if restantes:
        session["jogador_final"] = maletas[restantes[0]]
        session["origem_escolha"] = "troca"
        session.modified = True

    return redirect(url_for("resultado"))


@app.route("/manter")
def manter():
    escolhida = session.get("escolhida")
    maletas = session.get("maletas", [])

    if escolhida is not None and 0 <= escolhida < len(maletas):
        session["jogador_final"] = maletas[escolhida]
        session["origem_escolha"] = "mantida"
        session.modified = True

    return redirect(url_for("resultado"))


@app.route("/resultado")
def resultado():
    if "maletas" not in session or session.get("escolhida") is None:
        return redirect(url_for("index"))

    maleta_original = session["maletas"][session["escolhida"]]
    jogador = session.get("jogador_final", maleta_original)
    origem = session.get("origem_escolha", "mantida")
    fase = session.get("fase_global")
    ordem = get_ordem_atual()

    time = session.get("time", {})
    time[fase] = jogador
    session["time"] = time
    session.modified = True

    tem_proxima = ordem.index(fase) + 1 < len(ordem)

    return render_template(
        "resultado.html",
        jogador=jogador,
        maleta_original=maleta_original,
        origem=origem,
        tem_proxima=tem_proxima,
    )


@app.route("/proximo")
def proximo():
    atual = session.get("fase_global")
    if not atual:
        return redirect(url_for("index"))

    ordem = get_ordem_atual()
    idx = ordem.index(atual)

    if idx + 1 < len(ordem):
        session["fase_global"] = ordem[idx + 1]
        session.modified = True
        return redirect(url_for("iniciar"))

    return redirect(url_for("time_final"))


@app.route("/time_final")
def time_final():
    time = session.get("time", {})
    if not time:
        return redirect(url_for("index"))

    modo = session.get("modo", "5")
    overalls = [j["overall"] for j in time.values() if j]
    overall_time = round(sum(overalls) / len(overalls), 1) if overalls else 0

    return render_template(
        "time_final.html",
        time=time,
        overall_time=overall_time,
        modo=modo,
    )


@app.route("/reset")
def reset():
    session.clear()
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)