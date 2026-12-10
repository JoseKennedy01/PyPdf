(() => {
    const formulario = document.querySelector(".formulario-conversor");
    const operacao = document.getElementById("id_operacao");
    const campoPaginas = document.getElementById("campo-paginas");
    const paginas = document.getElementById("id_paginas");
    const arquivos = document.getElementById("id_arquivos");
    const resumo = document.getElementById("resumo-organizar");
    const estado = document.getElementById("estado-organizar");

    if (!formulario || !operacao || !campoPaginas || !paginas || !arquivos || !resumo || !estado) return;

    function atualizarResumoArquivos() {
        const selecionados = [...arquivos.files];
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
    arquivos.addEventListener("change", atualizarResumoArquivos);
    formulario.addEventListener("submit", () => {
        estado.hidden = false;
    });
    atualizarOperacao();
})();
