"use strict";

const API = "/api/alunos";
const CORES_AVATAR = [
    ["#dbeafe", "#1d4ed8"], ["#e0e7ff", "#4338ca"], ["#fae8ff", "#a21caf"],
    ["#ffedd5", "#c2410c"], ["#dcfce7", "#15803d"], ["#cffafe", "#0e7490"],
];

let alunos = [];

const $ = (id) => document.getElementById(id);
const form = $("formAluno");
const campoId = $("alunoId");
const campoNome = $("nome");
const inputsNotas = ["n1", "n2", "n3"].map($);
const tituloForm = $("tituloForm");
const btnSalvar = $("btnSalvar");
const btnCancelar = $("btnCancelar");
const mensagemErro = $("mensagemErro");
const previewMedia = $("previewMedia");
const filtroNome = $("filtroNome");
const filtroSituacao = $("filtroSituacao");
const tabela = $("tabelaAlunos");

/* ------------------------------------------------------------ utilitários */

// Escapa HTML antes de colocar texto vindo do servidor dentro de innerHTML.
function escaparHtml(texto) {
    const mapa = { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" };
    return String(texto).replace(/[&<>"']/g, (c) => mapa[c]);
}

// Chamada à API com tratamento de erro único (rede, JSON e status HTTP).
async function api(url, opcoes = {}) {
    let resposta;
    try {
        resposta = await fetch(url, opcoes);
    } catch {
        throw new Error("Não foi possível conectar ao servidor. Ele está rodando?");
    }
    let corpo = null;
    try { corpo = await resposta.json(); } catch { /* resposta sem JSON */ }
    if (!resposta.ok) throw new Error((corpo && corpo.erro) || "Erro inesperado.");
    return corpo;
}

function calcularSituacao(media) {
    if (media >= 7.0) return { texto: "Aprovado(a)", classe: "aprovado" };
    if (media >= 5.0) return { texto: "Em Recuperação", classe: "recuperacao" };
    return { texto: "Reprovado(a)", classe: "reprovado" };
}

function iniciais(nome) {
    const partes = nome.trim().split(/\s+/);
    if (partes.length === 1) return partes[0].slice(0, 2).toUpperCase();
    return (partes[0][0] + partes[partes.length - 1][0]).toUpperCase();
}

function corPorNome(nome) {
    let soma = 0;
    for (let i = 0; i < nome.length; i++) soma += nome.charCodeAt(i);
    return CORES_AVATAR[soma % CORES_AVATAR.length];
}

function mostrarErro(texto) {
    mensagemErro.textContent = texto;
}

/* ------------------------------------------------------------ formulário */

function lerNotas() {
    return inputsNotas.map((inp) => (inp.value.trim() === "" ? NaN : Number(inp.value)));
}

function atualizarPrevia() {
    const valores = lerNotas();
    if (valores.some((v) => Number.isNaN(v) || v < 0 || v > 10)) {
        previewMedia.innerHTML = "Prévia da média: <strong>—</strong>";
        return;
    }
    const media = Number(((valores[0] + valores[1] + valores[2]) / 3).toFixed(2));
    const sit = calcularSituacao(media);
    previewMedia.innerHTML =
        `Prévia: <strong>${media.toFixed(2)}</strong> ` +
        `<span class="badge pequeno ${sit.classe}">${sit.texto}</span>`;
}

function resetarFormulario() {
    campoId.value = "";
    tituloForm.textContent = "Cadastrar Novo Aluno";
    btnSalvar.textContent = "+ Adicionar";
    btnCancelar.hidden = true;
    mostrarErro("");
    form.reset();
    atualizarPrevia();
}

function iniciarEdicao(id) {
    const aluno = alunos.find((a) => a.id === id);
    if (!aluno) return;
    campoId.value = aluno.id;
    campoNome.value = aluno.nome;
    inputsNotas.forEach((inp, i) => (inp.value = aluno.notas[i]));
    tituloForm.textContent = `Editando Aluno #${aluno.id}`;
    btnSalvar.textContent = "💾 Salvar Alterações";
    btnCancelar.hidden = false;
    mostrarErro("");
    atualizarPrevia();
    form.scrollIntoView({ behavior: "smooth", block: "center" });
    campoNome.focus();
}

async function removerAluno(id) {
    const aluno = alunos.find((a) => a.id === id);
    if (!aluno || !confirm(`Excluir o aluno(a) "${aluno.nome}"?`)) return;
    try {
        await api(`${API}/${id}`, { method: "DELETE" });
        if (campoId.value === String(id)) resetarFormulario();
        await carregarAlunos();
    } catch (erro) {
        mostrarErro(erro.message);
    }
}

form.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    mostrarErro("");

    const nome = campoNome.value.trim();
    const notas = lerNotas();

    // Validação rápida no navegador (o servidor valida de novo, que é o que vale).
    if (!nome) return mostrarErro("Digite o nome do aluno.");
    if (notas.some(Number.isNaN)) return mostrarErro("Preencha as 3 notas.");
    if (notas.some((n) => n < 0 || n > 10)) return mostrarErro("As notas devem estar entre 0 e 10.");

    const idEdicao = campoId.value;
    btnSalvar.disabled = true; // evita duplo clique / cadastro duplicado
    try {
        await api(idEdicao ? `${API}/${idEdicao}` : API, {
            method: idEdicao ? "PUT" : "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ nome, notas }),
        });
        resetarFormulario();
        campoNome.focus();
        await carregarAlunos();
    } catch (erro) {
        mostrarErro(erro.message);
    } finally {
        btnSalvar.disabled = false;
    }
});

btnCancelar.addEventListener("click", resetarFormulario);
inputsNotas.forEach((inp) => inp.addEventListener("input", atualizarPrevia));

/* ------------------------------------------------------------ toolbar */

$("btnLimparTudo").addEventListener("click", async () => {
    if (alunos.length === 0) return;
    if (!confirm("Tem certeza que deseja remover todos os alunos do banco de dados?")) return;
    try {
        await api(API, { method: "DELETE" });
        resetarFormulario();
        await carregarAlunos();
    } catch (erro) {
        mostrarErro(erro.message);
    }
});

$("btnExportarCsv").addEventListener("click", () => {
    if (alunos.length === 0) return;
    const fmt = (n, casas) => n.toFixed(casas).replace(".", ",");
    const linhas = [["ID", "Aluno", "Nota 1", "Nota 2", "Nota 3", "Media", "Situacao"].join(";")];
    for (const a of alunos) {
        linhas.push([
            a.id,
            `"${a.nome.replace(/"/g, '""')}"`,
            fmt(a.notas[0], 1), fmt(a.notas[1], 1), fmt(a.notas[2], 1),
            fmt(a.media, 2),
            `"${a.situacao.texto}"`,
        ].join(";"));
    }
    // \uFEFF (BOM) faz o Excel abrir os acentos corretamente.
    const blob = new Blob(["\uFEFF" + linhas.join("\n")], { type: "text/csv;charset=utf-8;" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = "boletim_turma.csv";
    link.click();
    URL.revokeObjectURL(url);
});

filtroNome.addEventListener("input", renderizarTabela);
filtroSituacao.addEventListener("change", renderizarTabela);

// Um único listener para todos os botões Editar/Excluir (em vez de onclick inline).
tabela.addEventListener("click", (evento) => {
    const botao = evento.target.closest("button[data-acao]");
    if (!botao) return;
    const id = Number(botao.dataset.id);
    if (botao.dataset.acao === "editar") iniciarEdicao(id);
    else if (botao.dataset.acao === "excluir") removerAluno(id);
});

/* ------------------------------------------------------------ renderização */

function linhaVazia(icone, texto) {
    return `<tr><td colspan="6"><div class="empty-state">
        <span class="empty-icon">${icone}</span>${texto}</div></td></tr>`;
}

function renderizarEstatisticas() {
    const total = alunos.length;
    const contagem = { aprovado: 0, recuperacao: 0, reprovado: 0 };
    let somaMedias = 0;
    for (const aluno of alunos) {
        contagem[aluno.situacao.classe]++;
        somaMedias += aluno.media;
    }
    const pct = (n) => `${total ? Math.round((n / total) * 100) : 0}% da turma`;

    $("statTotal").textContent = total;
    $("statAprovados").textContent = contagem.aprovado;
    $("statRecuperacao").textContent = contagem.recuperacao;
    $("statReprovados").textContent = contagem.reprovado;
    $("statMedia").textContent = total ? (somaMedias / total).toFixed(2) : "0.00";
    $("pctAprovados").textContent = pct(contagem.aprovado);
    $("pctRecuperacao").textContent = pct(contagem.recuperacao);
    $("pctReprovados").textContent = pct(contagem.reprovado);
}

function renderizarTabela() {
    if (alunos.length === 0) {
        tabela.innerHTML = linhaVazia("📋", "Nenhum aluno cadastrado até o momento.");
        return;
    }

    const termo = filtroNome.value.trim().toLowerCase();
    const situacao = filtroSituacao.value;
    const filtrados = alunos.filter(
        (a) =>
            a.nome.toLowerCase().includes(termo) &&
            (situacao === "todos" || a.situacao.classe === situacao)
    );

    if (filtrados.length === 0) {
        tabela.innerHTML = linhaVazia("🔎", "Nenhum aluno encontrado com os filtros atuais.");
        return;
    }

    tabela.innerHTML = filtrados.map((aluno) => {
        const [bg, cor] = corPorNome(aluno.nome);
        const nome = escaparHtml(aluno.nome);
        const notasHtml = aluno.notas.map((n) => `<span class="nota-chip">${n.toFixed(1)}</span>`).join("");
        const largura = Math.min(100, Math.max(0, aluno.media * 10));
        return `
            <tr>
                <td class="id-cell">#${aluno.id}</td>
                <td><div class="aluno-info">
                    <span class="avatar" style="background:${bg};color:${cor};">${escaparHtml(iniciais(aluno.nome))}</span>
                    <strong>${nome}</strong>
                </div></td>
                <td><div class="notas-grupo">${notasHtml}</div></td>
                <td><div class="media-cell">
                    <strong class="media-valor">${aluno.media.toFixed(2)}</strong>
                    <div class="progress-bg"><div class="progress-fill ${aluno.situacao.classe}" style="width:${largura}%;"></div></div>
                </div></td>
                <td><span class="badge ${aluno.situacao.classe}">${aluno.situacao.texto}</span></td>
                <td class="acoes-cell"><div class="acoes-grupo">
                    <button type="button" class="btn-edit" data-acao="editar" data-id="${aluno.id}" title="Editar aluno">Editar</button>
                    <button type="button" class="btn-delete" data-acao="excluir" data-id="${aluno.id}" title="Excluir aluno">Excluir</button>
                </div></td>
            </tr>`;
    }).join("");
}

async function carregarAlunos() {
    try {
        alunos = await api(API);
    } catch (erro) {
        mostrarErro(erro.message);
        return;
    }
    renderizarEstatisticas();
    renderizarTabela();
}

carregarAlunos();
