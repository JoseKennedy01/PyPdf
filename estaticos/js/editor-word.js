(() => {
    const dados = document.getElementById("blocos-editor-dados");
    const corpo = document.getElementById("corpo-editor");
    const status = document.getElementById("estado-editor");
    const botaoBaixar = document.getElementById("baixar-word");
    if (!dados || !corpo || !status || !botaoBaixar) return;

    let blocos;
    try { blocos = JSON.parse(dados.textContent); }
    catch { status.textContent = "Não foi possível carregar o documento."; return; }

    for (const bloco of blocos) {
        const elemento = document.createElement(bloco.tipo === "titulo" ? "h1" : "p");
        for (const run of bloco.runs || [{ texto: bloco.texto }]) {
            let trecho = document.createTextNode(run.texto);
            for (const [tag, ativo] of [["u", run.sublinhado], ["em", run.italico], ["strong", run.negrito]]) {
                if (!ativo) continue;
                const moldura = document.createElement(tag);
                moldura.append(trecho);
                trecho = moldura;
            }
            elemento.append(trecho);
        }
        corpo.append(elemento);
    }

    document.querySelectorAll("[data-formato]").forEach((botao) => {
        botao.addEventListener("mousedown", (evento) => evento.preventDefault());
        botao.addEventListener("click", () => {
            const formato = botao.dataset.formato;
            const valor = formato === "h1" ? "H1" : formato === "p" ? "P" : null;
            document.execCommand(formato === "h1" || formato === "p" ? "formatBlock" : formato, false, valor);
            corpo.focus();
        });
    });

    function coletarRuns(elemento) {
        const runs = [];
        function visitar(no, formatacao = {}) {
            if (no.nodeType === Node.TEXT_NODE) {
                if (no.nodeValue) runs.push({ texto: no.nodeValue, ...formatacao });
                return;
            }
            if (no.nodeType !== Node.ELEMENT_NODE) return;
            const tag = no.tagName;
            const estilo = {
                negrito: formatacao.negrito || tag === "B" || tag === "STRONG",
                italico: formatacao.italico || tag === "I" || tag === "EM",
                sublinhado: formatacao.sublinhado || tag === "U",
            };
            for (const filho of no.childNodes) visitar(filho, estilo);
        }
        visitar(elemento);
        return runs;
    }

    function coletarBlocos() {
        const resultado = [];
        for (const elemento of corpo.children) {
            if (elemento.tagName === "UL" || elemento.tagName === "OL") {
                for (const item of elemento.children) resultado.push({ tipo: "lista", texto: item.textContent, runs: coletarRuns(item) });
            } else if (elemento.tagName === "LI") resultado.push({ tipo: "lista", texto: elemento.textContent, runs: coletarRuns(elemento) });
            else resultado.push({ tipo: ["H1", "H2"].includes(elemento.tagName) ? "titulo" : "paragrafo", texto: elemento.textContent, runs: coletarRuns(elemento) });
        }
        return resultado;
    }

    botaoBaixar.addEventListener("click", async () => {
        botaoBaixar.disabled = true;
        status.textContent = "Gerando o documento Word…";
        const csrf = document.querySelector("#csrf-token-editor input[name='csrfmiddlewaretoken']")?.value;
        try {
            const resposta = await fetch(botaoBaixar.dataset.urlExportar, {
                method: "POST",
                headers: { "Content-Type": "application/json", "X-CSRFToken": csrf },
                body: JSON.stringify({ blocos: coletarBlocos() }),
                credentials: "same-origin",
            });
            if (!resposta.ok) {
                const erro = await resposta.json().catch(() => ({}));
                throw new Error(erro.erro || "Não foi possível gerar o arquivo.");
            }
            const url = URL.createObjectURL(await resposta.blob());
            const link = document.createElement("a");
            link.href = url;
            link.download = "documento-editado.docx";
            link.click();
            window.setTimeout(() => URL.revokeObjectURL(url), 1000);
            status.textContent = "Documento editado baixado.";
        } catch (erro) { status.textContent = erro.message; }
        finally { botaoBaixar.disabled = false; }
    });
})();
