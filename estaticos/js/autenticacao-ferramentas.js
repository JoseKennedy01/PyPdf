// Os visitantes podem explorar cada formulário; o processamento começa após o login.
(() => {
    const formularios = [...document.querySelectorAll("form[data-login-url]")];

    function atualizarDestino(formulario) {
        const link = formulario.parentElement.querySelector("[data-acao-login]")
            || formulario.querySelector("[data-acao-login]");
        if (!link) return;

        const destino = new URL(formulario.action || window.location.href, window.location.origin);
        for (const campo of formulario.elements) {
            if (!campo.name || campo.disabled || ["file", "password", "hidden", "submit"].includes(campo.type)) continue;
            if (campo.type === "checkbox" && !campo.checked) continue;
            if (campo.type === "radio" && !campo.checked) continue;
            if (campo.tagName === "SELECT" && campo.multiple) continue;
            destino.searchParams.set(campo.name, campo.value);
        }
        if (destino.pathname.endsWith("/conversor/")) destino.searchParams.set("retomar", "1");

        const login = new URL(formulario.dataset.loginUrl, window.location.origin);
        login.searchParams.set("next", `${destino.pathname}${destino.search}`);
        link.href = login.href;
    }

    for (const formulario of formularios) {
        const atualizar = () => atualizarDestino(formulario);
        formulario.addEventListener("change", atualizar);
        formulario.addEventListener("input", atualizar);
        formulario.addEventListener("submit", (evento) => {
            evento.preventDefault();
            atualizarDestino(formulario);
            const link = formulario.parentElement.querySelector("[data-acao-login]")
                || formulario.querySelector("[data-acao-login]");
            if (link) window.location.assign(link.href);
        });
        atualizar();

        formulario.querySelectorAll("[data-resumo-arquivo]").forEach((campo) => {
            const resumo = document.querySelector(campo.dataset.resumoArquivo);
            campo.addEventListener("change", () => {
                if (!resumo) return;
                const arquivos = [...(campo.files || [])];
                resumo.classList.toggle("resumo-arquivo--selecionado", arquivos.length > 0);
                resumo.textContent = arquivos.length
                    ? arquivos.map((arquivo) => arquivo.name).join(", ")
                    : "Nenhum arquivo escolhido.";
            });
        });
    }
})();
