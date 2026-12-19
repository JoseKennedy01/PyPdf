// Envia formulários de ferramentas e inicia o download sem deixar o estado preso.
(() => {
    const formularios = document.querySelectorAll(".formulario-conversor");

    function nomeDoArquivo(resposta) {
        const disposicao = resposta.headers.get("Content-Disposition") || "";
        const nomeUtf8 = disposicao.match(/filename\*=UTF-8''([^;]+)/i)?.[1];
        if (nomeUtf8) {
            try { return decodeURIComponent(nomeUtf8.replace(/^"|"$/g, "")); }
            catch { /* usa o nome simples abaixo */ }
        }
        return disposicao.match(/filename="?([^";]+)"?/i)?.[1] || "resultado";
    }

    async function mensagemDeErro(resposta) {
        const tipo = resposta.headers.get("Content-Type") || "";
        if (tipo.includes("application/json")) {
            const dados = await resposta.json();
            return dados.erro || dados.mensagem || "Não foi possível processar o arquivo. Confira os dados e tente novamente.";
        }
        if (tipo.includes("text/html")) {
            const html = await resposta.text();
            const documento = new DOMParser().parseFromString(html, "text/html");
            const erro = documento.querySelector(".erro-conversor, .erro-campo-conversor, .erro-formulario, .erro-campo");
            if (erro?.textContent.trim()) return erro.textContent.trim().replace(/\s+/g, " ");
        }
        return "Não foi possível processar o arquivo. Confira os dados e tente novamente.";
    }

    function iniciarDownload(blob, nome) {
        const url = URL.createObjectURL(blob);
        const link = document.createElement("a");
        link.href = url;
        link.download = nome;
        link.hidden = true;
        document.body.append(link);
        link.click();
        link.remove();
        window.setTimeout(() => URL.revokeObjectURL(url), 1000);
    }

    for (const formulario of formularios) {
        const botao = formulario.querySelector("button[type='submit']");
        const estado = formulario.querySelector(".estado-processamento");
        let enviando = false;

        formulario.querySelectorAll("[data-resumo-arquivo]").forEach((campo) => {
            const resumo = document.querySelector(campo.dataset.resumoArquivo);
            campo.addEventListener("change", () => {
                if (!resumo) return;
                const arquivos = [...(campo.files || [])];
                resumo.classList.toggle("resumo-arquivo--selecionado", arquivos.length > 0);
                if (!arquivos.length) {
                    resumo.textContent = "Nenhum arquivo escolhido.";
                    return;
                }
                const total = arquivos.reduce((soma, arquivo) => soma + arquivo.size, 0);
                const tamanho = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 2 })
                    .format(total / (1024 * 1024));
                resumo.textContent = arquivos.length === 1
                    ? `${arquivos[0].name} (${tamanho} MB)`
                    : `${arquivos.length} arquivos: ${arquivos.map((arquivo) => arquivo.name).join(", ")} (${tamanho} MB no total).`;
            });
        });

        formulario.addEventListener("submit", async (evento) => {
            if (evento.defaultPrevented || enviando || !formulario.reportValidity()) return;
            evento.preventDefault();
            enviando = true;
            formulario.setAttribute("aria-busy", "true");
            if (botao) botao.disabled = true;
            if (estado) {
                estado.dataset.estado = "enviando";
                estado.setAttribute("role", "status");
                estado.setAttribute("aria-live", "polite");
                estado.textContent = "Enviando e processando seu arquivo. O download começará quando estiver pronto.";
                estado.hidden = false;
            }

            try {
                const resposta = await fetch(formulario.action || window.location.href, {
                    method: (formulario.method || "post").toUpperCase(),
                    body: new FormData(formulario),
                    credentials: "same-origin",
                    headers: { "X-Requested-With": "XMLHttpRequest" },
                });
                const disposicao = resposta.headers.get("Content-Disposition") || "";
                if (!resposta.ok || !disposicao.toLowerCase().includes("attachment")) {
                    throw new Error(await mensagemDeErro(resposta));
                }

                iniciarDownload(await resposta.blob(), nomeDoArquivo(resposta));
                if (estado) {
                    estado.dataset.estado = "sucesso";
                    estado.textContent = "Arquivo processado. O download foi iniciado.";
                }
            } catch (erro) {
                if (estado) {
                    estado.dataset.estado = "erro";
                    estado.setAttribute("role", "alert");
                    estado.setAttribute("aria-live", "assertive");
                    estado.textContent = erro.message || "O envio falhou. Verifique sua conexão e tente novamente.";
                }
            } finally {
                enviando = false;
                formulario.removeAttribute("aria-busy");
                if (botao) botao.disabled = false;
            }
        });
    }
})();
