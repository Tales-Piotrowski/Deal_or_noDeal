"use strict";

const STORAGE_KEY = "deal-or-no-deal-state";
const root = document.querySelector("#app");
const mode5Positions = {
    goleiro: ["goleiro"],
    defensor: ["zagueiro"],
    lateral: ["lateral_direito", "lateral_esquerdo"],
    meio: ["volante", "meia_central", "armador"],
    atacante: ["ponta_esquerda", "ponta_direita", "atacante"],
};
const mode11Positions = { zagueiro_1: ["zagueiro"], zagueiro_2: ["zagueiro"] };
let data;
let state = loadState();

function loadState() {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (!saved) return null;
    try {
        return JSON.parse(saved);
    } catch (error) {
        if (!(error instanceof SyntaxError)) throw error;
        localStorage.removeItem(STORAGE_KEY);
        return null;
    }
}

function save() {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
}

function escapeHtml(value) {
    return String(value).replace(/[&<>"']/g, (character) => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;",
    })[character]);
}

function randomItem(items) {
    return items[Math.floor(Math.random() * items.length)];
}

function shuffled(items) {
    const result = [...items];
    for (let i = result.length - 1; i > 0; i -= 1) {
        const j = Math.floor(Math.random() * (i + 1));
        [result[i], result[j]] = [result[j], result[i]];
    }
    return result;
}

function randomPlayers(position) {
    const mode = state.mode;
    const keys = mode === "5"
        ? (mode5Positions[position] || [position])
        : (mode11Positions[position] || [position]);
    let pool = keys.flatMap((key) => data.jogadores[key] || []);

    if (position === "zagueiro_2" && state.team.zagueiro_1) {
        pool = pool.filter((player) => player.nome !== state.team.zagueiro_1.nome);
    }

    const high = pool.filter((player) => player.tier === "alto");
    const medium = pool.filter((player) => player.tier === "medio");
    const low = pool.filter((player) => player.tier === "baixo");
    let selected;
    if (high.length >= 3 && medium.length >= 4 && low.length >= 3) {
        selected = [
            ...sample(high, 3),
            ...sample(medium, 4),
            ...sample(low, 3),
        ];
    } else {
        selected = sample(pool, Math.min(10, pool.length));
    }
    return shuffled(selected);
}

function sample(items, count) {
    return shuffled(items).slice(0, count);
}

function startGame(mode) {
    const order = data.ordens[mode];
    state = {
        mode,
        position: order[0],
        team: Object.fromEntries(order.map((position) => [position, null])),
    };
    startRound();
}

function startRound() {
    state.suitcases = randomPlayers(state.position);
    state.chosen = null;
    state.opened = [];
    state.lastOpened = null;
    state.showReveal = false;
    state.rounds = [3, 3, 2];
    state.roundIndex = 0;
    state.toOpen = state.rounds[0];
    state.offerActive = false;
    state.finalOfferMade = false;
    state.phase = "choose";
    delete state.offer;
    delete state.finalPlayer;
    delete state.origin;
    save();
    render();
}

function remainingSuitcases() {
    return state.suitcases
        .map((_, index) => index)
        .filter((index) => !state.opened.includes(index) && index !== state.chosen);
}

function createOffer() {
    const average = state.suitcases
        .filter((_, index) => !state.opened.includes(index))
        .reduce((total, player) => total + player.overall, 0)
        / state.suitcases.filter((_, index) => !state.opened.includes(index)).length;
    let target = average + (Math.random() * 5.5 - 4);
    if (Math.random() < 0.15) target += Math.random() * 3 + 2;
    target = Math.max(70, Math.min(99, target));

    const keys = state.mode === "5"
        ? (mode5Positions[state.position] || [state.position])
        : (mode11Positions[state.position] || [state.position]);
    let candidates = keys.flatMap((key) => data.externos[key] || []);
    if (state.position === "zagueiro_2" && state.team.zagueiro_1) {
        const filtered = candidates.filter(
            (player) => player.nome !== state.team.zagueiro_1.nome,
        );
        if (filtered.length) candidates = filtered;
    }
    const close = candidates.filter((player) => Math.abs(player.overall - target) <= 3);
    return close.length
        ? randomItem(close)
        : candidates.reduce((best, player) => (
            Math.abs(player.overall - target) < Math.abs(best.overall - target)
                ? player
                : best
        ));
}

function tierList(tier, isModal = false) {
    const players = state.suitcases
        .map((player, index) => ({ player, index }))
        .filter(({ player }) => player.tier === tier);
    const listItems = players.map(({ player, index }) => `
        <li class="${state.opened.includes(index) ? "eliminado" : ""}">
            ${escapeHtml(player.nome)}
        </li>`).join("");
    if (isModal) {
        const labels = { alto: "Tier Alto", medio: "Tier Médio", baixo: "Tier Baixo" };
        return `<h5>${labels[tier]}</h5><ul>${listItems}</ul>`;
    }
    const labels = { alto: "Tier Alto", medio: "Tier Médio", baixo: "Tier Baixo" };
    return `<h4>${labels[tier]}</h4><ul class="tier-lista ${tier}">${listItems}</ul>`;
}

function button(action, label, style = "") {
    return `<button class="botao ${style}" data-action="${action}">${label}</button>`;
}

function renderHome() {
    root.innerHTML = `
        <div class="hero-card">
            <h1>Deal or No Deal ⚽</h1>
            <h3>Monte o melhor time possível!</h3>
            <p>Escolha entre uma partida rápida de <strong>5 posições</strong> ou o desafio completo de <strong>11 jogadores</strong>.</p>
            <ul class="regras-lista">
                <li>1. Em cada posição, há <strong>10 maletas</strong> com jogadores de tier <strong>Alto, Médio ou Baixo</strong> (o overall é secreto!).</li>
                <li>2. Escolha <strong>1 maleta</strong> para ser a sua.</li>
                <li>3. Abra as outras na sequência <strong>3, 3 e 2</strong>. Após cada rodada, o banqueiro faz uma proposta baseada na média dos jogadores restantes.</li>
                <li>4. No final, se recusar tudo e sobrarem 2 maletas, decida entre <strong>manter</strong> a sua ou <strong>trocar</strong>.</li>
            </ul>
            <div>
                ${button("start-5", "⚡ Time de 5", "botao-verde")}
                ${button("start-11", "🏟️ Time de 11", "botao-secundario")}
            </div>
        </div>`;
}

function renderGame() {
    const positionName = data.nomes_posicoes[state.position] || state.position;
    const remaining = remainingSuitcases();
    let offer = null;
    let final = false;
    let revealed = null;

    if (state.showReveal && state.lastOpened !== null) {
        revealed = state.suitcases[state.lastOpened];
    } else {
        if (remaining.length === 1 && state.phase === "play") {
            if (!state.finalOfferMade) state.offerActive = true;
            else final = true;
        }
        if (state.offerActive) {
            if (!state.offer) state.offer = createOffer();
            offer = state.offer;
        }
    }
    save();

    const message = state.phase === "choose"
        ? `Escolha a maleta do seu ${positionName}`
        : revealed
            ? `Maleta ${state.lastOpened + 1} aberta!`
            : final
                ? "Decisão final! Trocar ou manter sua maleta?"
                : state.offerActive
                    ? "📞 O banqueiro fez uma oferta!"
                    : `Abra ${state.toOpen} maleta(s)`;

    const suitcases = state.suitcases.map((player, index) => {
        if (state.chosen === null) {
            return `<button class="maleta" data-action="choose" data-index="${index}">
                <img class="icone-maleta" src="https://img.icons8.com/?size=100&id=i4g6BmsilKFZ&format=png&color=FFFFFF" alt="Maleta">
                <span class="maleta-numero">${index + 1}</span><span class="maleta-label">Escolher</span>
            </button>`;
        }
        if (index === state.chosen) {
            return `<div class="maleta sua"><img class="icone-maleta" src="https://img.icons8.com/?size=100&id=i4g6BmsilKFZ&format=png&color=FFFFFF" alt="Sua maleta"><span class="maleta-numero">${index + 1}</span><span class="maleta-label">SUA</span></div>`;
        }
        if (state.opened.includes(index)) {
            const newest = index === state.lastOpened ? "nova" : "";
            return `<div class="maleta aberta ${newest}">
                <span class="maleta-nome">${escapeHtml(player.nome)}</span>
                <span class="badge-tier tier-${player.tier}">${player.tier}</span>
            </div>`;
        }
        return `<button class="maleta" data-action="open" data-index="${index}">
            <img class="icone-maleta" src="https://img.icons8.com/?size=100&id=i4g6BmsilKFZ&format=png&color=FFFFFF" alt="Maleta">
            <span class="maleta-numero">${index + 1}</span><span class="maleta-label">Abrir</span>
        </button>`;
    }).join("");

    let modal = "";
    if (revealed) {
        modal = `<div class="modal-overlay"><div class="modal-box modal-revelacao">
            <p class="modal-sub">💼 Maleta ${state.lastOpened + 1} aberta</p>
            <p class="oferta-nome">${escapeHtml(revealed.nome)}</p>
            <p><span class="badge-tier tier-${revealed.tier}">Tier ${revealed.tier}</span></p>
            <div class="modal-acoes">${button("continue-reveal", "Continuar", "botao-verde")}</div>
        </div></div>`;
    } else if (offer) {
        modal = `<div class="modal-overlay"><div class="modal-box painel-oferta">
            <p class="modal-sub">📞 Ligação do Banqueiro</p>
            <h2>Oferta para ${escapeHtml(positionName)}</h2>
            <p class="oferta-nome">${escapeHtml(offer.nome)}</p>
            <p><span class="badge-tier tier-${offer.tier}">Tier ${offer.tier}</span></p>
            <div class="modal-acoes">
                ${button("deal", "Aceitar (Deal)", "botao-verde")}
                ${button("no-deal", "Recusar (No Deal)")}
            </div>
            <details class="modal-lista-jogadores">
                <summary>📋 Ver jogadores da rodada (abertos / restantes)</summary>
                <div class="modal-lista-conteudo">${["alto", "medio", "baixo"].map((tier) => tierList(tier, true)).join("")}</div>
            </details>
        </div></div>`;
    } else if (final) {
        modal = `<div class="modal-overlay"><div class="modal-box">
            <p class="modal-sub">🎯 Reta Final</p><h2>Decisão Final!</h2>
            <p style="color:#cbd5e1;margin-bottom:18px">Sobraram apenas a sua maleta e mais uma. O que deseja fazer?</p>
            <div class="modal-acoes">
                ${button("swap", "Trocar de maleta", "botao-secundario")}
                ${button("keep", "Manter a minha", "botao-verde")}
            </div>
            <details class="modal-lista-jogadores">
                <summary>📋 Ver jogadores da rodada (abertos / restantes)</summary>
                <div class="modal-lista-conteudo">${["alto", "medio", "baixo"].map((tier) => tierList(tier, true)).join("")}</div>
            </details>
        </div></div>`;
    }

    root.innerHTML = `
        <div class="container-jogo">
            <header class="topbar">
                <div><h1>Deal or No Deal ⚽</h1><span class="pos-badge">${escapeHtml(positionName)}</span></div>
                <div class="mensagem-compacta">${escapeHtml(message)}</div>
            </header>
            <div class="jogo-layout">
                <div class="grid">${suitcases}</div>
                <aside class="sidebar-tiers">${["alto", "medio", "baixo"].map((tier) => tierList(tier)).join("")}</aside>
            </div>
            ${modal}
        </div>`;
}

function finalize(player, origin) {
    state.finalPlayer = player;
    state.origin = origin;
    state.team[state.position] = player;
    state.screen = "result";
    save();
    render();
}

function renderResult() {
    const original = state.suitcases[state.chosen];
    const player = state.finalPlayer || original;
    const originMessages = {
        banco: "Você aceitou a oferta do banqueiro!",
        troca: "Você trocou de maleta na decisão final!",
        mantida: "Você manteve a sua maleta original!",
    };
    const positions = data.ordens[state.mode];
    const hasNext = positions.indexOf(state.position) < positions.length - 1;
    const allSuitcases = state.suitcases.map((item) => `
        <div class="jogador-mini">
            <div class="maleta-nome">${escapeHtml(item.nome)}</div>
            <div style="margin:4px 0;font-weight:700;color:#f4a261">OVR ${item.overall}</div>
            <span class="badge-tier tier-${item.tier}">${item.tier}</span>
        </div>`).join("");
    root.innerHTML = `
        <h1>Resultado da Posição</h1>
        <div class="painel">
            <h3>${originMessages[state.origin] || originMessages.mantida}</h3>
            <p class="oferta-nome">${escapeHtml(player.nome)}</p>
            <p>${escapeHtml(player.posicao)}</p>
            <p class="overall-destaque">OVR ${player.overall}</p>
            <p><span class="badge-tier tier-${player.tier}">Tier ${player.tier}</span></p>
            ${state.origin !== "mantida" ? `<p style="margin-top:14px;color:#cbd5e1;font-size:.95rem">Na sua maleta original estava: <strong>${escapeHtml(original.nome)}</strong> (OVR ${original.overall}).</p>` : ""}
            <div style="margin-top:20px">
                ${button("next", hasNext ? "Próxima Posição" : "Ver Time Final", "botao-verde")}
                ${button("reset", "Reiniciar Jogo", "botao-secundario")}
            </div>
        </div>
        <h2 style="margin-top:32px">Todas as maletas da rodada</h2>
        <div class="resultado-grid">${allSuitcases}</div>`;
}

const formations = {
    "11": [
        [["ponta_esquerda", "PE"], ["atacante", "ATA"], ["ponta_direita", "PD"]],
        [["armador", "ARM"]],
        [["volante", "VOL"], ["meia_central", "MC"]],
        [["lateral_esquerdo", "LE"], ["zagueiro_1", "ZAG"], ["zagueiro_2", "ZAG"], ["lateral_direito", "LD"]],
        [["goleiro", "GOL"]],
    ],
    "5": [
        [["atacante", "ATA"]],
        [["meio", "MEI"]],
        [["defensor", "ZAG"], ["lateral", "LAT"]],
        [["goleiro", "GOL"]],
    ],
};

function renderFinalTeam() {
    const players = Object.values(state.team).filter(Boolean);
    const average = players.length
        ? (players.reduce((total, player) => total + player.overall, 0) / players.length).toFixed(1)
        : "0.0";
    const formation = formations[state.mode].map((line) => `
        <div class="linha-tatica">
            ${line.map(([key, tag]) => {
                const player = state.team[key];
                if (!player) return "";
                const modifier = state.mode === "11" ? "card-campo-11" : "";
                return `<div class="card-campo ${modifier}">
                    <span class="pos-tag">${tag}</span>
                    <div class="nome-campo">${escapeHtml(player.nome)}</div>
                    <div class="ovr-campo">OVR ${player.overall}</div>
                    <span class="badge-tier tier-${player.tier}">${player.tier}</span>
                </div>`;
            }).join("")}
        </div>`).join("");
    root.innerHTML = `
        <h1>Seu Time Final ⚽</h1>
        <p class="overall-destaque">Overall do Time: ${average}</p>
        <div class="campinho ${state.mode === "11" ? "campinho-11" : ""}">
            <div class="linha-meio"></div><div class="circulo-central"></div><div class="area-gol"></div>
            ${formation}
        </div>
        <div style="margin-top:20px">${button("reset", "Jogar Novamente", "botao-verde")}</div>`;
}

function render() {
    if (!state) return renderHome();
    if (state.screen === "result") return renderResult();
    if (state.screen === "final") return renderFinalTeam();
    renderGame();
}

root.addEventListener("click", (event) => {
    const control = event.target.closest("[data-action]");
    if (!control) return;
    const { action } = control.dataset;

    if (action === "start-5" || action === "start-11") {
        startGame(action === "start-5" ? "5" : "11");
    } else if (action === "choose" && state.phase === "choose") {
        state.chosen = Number(control.dataset.index);
        state.phase = "play";
        save();
        render();
    } else if (action === "open" && state.phase === "play" && !state.offerActive && !state.showReveal) {
        const index = Number(control.dataset.index);
        if (index === state.chosen || state.opened.includes(index)) return;
        if (remainingSuitcases().length <= 1) return;
        state.opened.push(index);
        state.lastOpened = index;
        state.toOpen = Math.max(0, state.toOpen - 1);
        state.showReveal = true;
        save();
        render();
    } else if (action === "continue-reveal" && state.showReveal) {
        state.showReveal = false;
        if (state.toOpen === 0) state.offerActive = true;
        save();
        render();
    } else if (action === "deal" && state.offerActive && state.offer) {
        finalize(state.offer, "banco");
    } else if (action === "no-deal" && state.offerActive) {
        delete state.offer;
        if (remainingSuitcases().length === 1) {
            state.offerActive = false;
            state.finalOfferMade = true;
        } else {
            state.offerActive = false;
            state.roundIndex += 1;
            if (state.roundIndex < state.rounds.length) {
                state.toOpen = state.rounds[state.roundIndex];
            }
        }
        save();
        render();
    } else if (action === "swap" || action === "keep") {
        const remaining = remainingSuitcases();
        if (action === "swap" && remaining.length) {
            finalize(state.suitcases[remaining[0]], "troca");
        } else if (action === "keep" && state.chosen !== null) {
            finalize(state.suitcases[state.chosen], "mantida");
        }
    } else if (action === "next") {
        const order = data.ordens[state.mode];
        const nextPosition = order[order.indexOf(state.position) + 1];
        if (nextPosition) {
            state.position = nextPosition;
            state.screen = "game";
            startRound();
        } else {
            state.screen = "final";
            save();
            render();
        }
    } else if (action === "reset") {
        state = null;
        localStorage.removeItem(STORAGE_KEY);
        render();
    }
});

fetch("./static/jogadores.json")
    .then((response) => {
        if (!response.ok) throw new Error(`Falha ao carregar os jogadores (${response.status}).`);
        return response.json();
    })
    .then((playersData) => {
        data = playersData;
        render();
    })
    .catch((error) => {
        root.innerHTML = `<div class="painel"><h1>Não foi possível carregar o jogo</h1><p>${escapeHtml(error.message)}</p></div>`;
    });
