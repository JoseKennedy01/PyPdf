(() => {
    const formulario = document.querySelector(".formulario-conversor");
    const operacao = document.getElementById("id_operacao");
    const campoPaginas = document.getElementById("campo-paginas");
    const paginas = document.getElementById("id_paginas");
    const arquivos = document.getElementById("id_arquivos");
    const resumo = document.getElementById("resumo-organizar");
    const estado = document.getElementById("estado-organizar");

    if (!formulario || !operacao || !campoPaginas || !paginas || !arquivos || !resumo || !estado) return;

    function atualizarOperacao() {
        const precisaDePaginas = ["extrair", "excluir", "reordenar"].includes(operacao.value);
        campoPaginas.hidden = !precisaDePaginas;
        paginas.required = precisaDePaginas;
        arquivos.multiple = operacao.value === "juntar";
        arquivos.required = true;
        resumo.textContent = arquivos.files.length
            ? `${arquivos.files.length} arquivo(s) selecionado(s).`
            : "Nenhum arquivo escolhido.";
    }

    operacao.addEventListener("change", atualizarOperacao);
    arquivos.addEventListener("change", atualizarOperacao);
    formulario.addEventListener("submit", () => {
        estado.hidden = false;
    });
    atualizarOperacao();
})();
