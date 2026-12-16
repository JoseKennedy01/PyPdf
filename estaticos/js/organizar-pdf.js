(() => {
    const formulario = document.querySelector(".formulario-conversor");
    const operacao = document.getElementById("id_operacao");
    const campoPaginas = document.getElementById("campo-paginas");
    const paginas = document.getElementById("id_paginas");
    const arquivos = document.getElementById("id_arquivos");
    const resumo = document.getElementById("resumo-organizar");
    const estado = document.getElementById("estado-organizar");
    const linksAutenticacao = document.querySelectorAll("[data-url-autenticacao]");

    if (!formulario || !operacao || !campoPaginas || !paginas || !arquivos || !resumo) return;

    function atualizarDestinoDepoisDoLogin() {
        const destino = new URL(formulario.action, window.location.origin);
        if (operacao.value) destino.searchParams.set("operacao", operacao.value);

        for (const link of linksAutenticacao) {
            const urlAutenticacao = new URL(link.dataset.urlAutenticacao, window.location.origin);
            urlAutenticacao.searchParams.set("next", `${destino.pathname}${destino.search}`);
            link.href = urlAutenticacao.href;
        }
    }

    function atualizarResumoArquivos() {
        const selecionados = [...arquivos.files];
        resumo.classList.toggle("resumo-arquivo--selecionado", selecionados.length > 0);
        if (!selecionados.length) {
            resumo.textContent = "Nenhum arquivo escolhido.";
            return;
        }

        const tamanhoTotal = selecionados.reduce((total, arquivo) => total + arquivo.size, 0);
        const nomes = selecionados.map((arquivo) => arquivo.name).join(", ");
        const tamanhoMb = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 2 })
            .format(tamanhoTotal / (1024 * 1024));
        resumo.textContent = `${selecionados.length} arquivo(s): ${nomes} (${tamanhoMb} MB no total).`;
    }

    function atualizarOperacao() {
        const precisaDePaginas = ["extrair", "excluir", "reordenar"].includes(operacao.value);
        campoPaginas.hidden = !precisaDePaginas;
        paginas.required = precisaDePaginas;
        arquivos.multiple = operacao.value === "juntar";
        arquivos.required = true;
        atualizarResumoArquivos();
    }

    operacao.addEventListener("change", atualizarOperacao);
    operacao.addEventListener("change", atualizarDestinoDepoisDoLogin);
    arquivos.addEventListener("change", atualizarResumoArquivos);
    formulario.addEventListener("submit", () => {
        if (estado) estado.hidden = false;
    });
    atualizarOperacao();
    atualizarDestinoDepoisDoLogin();
})();
