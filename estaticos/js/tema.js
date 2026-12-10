(() => {
    const chavePreferencia = "pypdf-tema";
    const documento = document.documentElement;

    try {
        if (localStorage.getItem(chavePreferencia) === "escuro") {
            documento.dataset.tema = "escuro";
        }
    } catch {
        // O tema claro continua disponível quando o navegador bloqueia o armazenamento.
    }

    window.addEventListener("DOMContentLoaded", () => {
        const botao = document.getElementById("alternar-tema");
        if (!botao) return;

        const icone = botao.querySelector(".alternar-tema__icone");
        const texto = botao.querySelector(".alternar-tema__texto");

        function atualizarBotao() {
            const modoEscuroAtivo = documento.dataset.tema === "escuro";
            botao.setAttribute("aria-pressed", String(modoEscuroAtivo));
            botao.setAttribute(
                "aria-label",
                modoEscuroAtivo ? "Ativar modo claro" : "Ativar modo escuro",
            );
            if (icone) icone.textContent = modoEscuroAtivo ? "☀" : "☾";
            if (texto) texto.textContent = modoEscuroAtivo ? "Modo claro" : "Modo escuro";
        }

        botao.addEventListener("click", () => {
            const novoTema = documento.dataset.tema === "escuro" ? "claro" : "escuro";
            if (novoTema === "claro") {
                delete documento.dataset.tema;
            } else {
                documento.dataset.tema = novoTema;
            }

            try {
                localStorage.setItem(chavePreferencia, novoTema);
            } catch {
                // A escolha permanece ativa nesta página, mesmo sem armazenamento local.
            }

            atualizarBotao();
        });

        atualizarBotao();
    });
})();
