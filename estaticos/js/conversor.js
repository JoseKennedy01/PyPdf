// Mostra nome e tamanho do arquivo escolhido sem inserir o nome como HTML.
(() => {
    const campoArquivo = document.querySelector(
        "#formulario-conversao input[type='file']",
    );
    const resumoArquivo = document.getElementById("resumo-arquivo");

    // A página pode carregar este arquivo apenas no template do conversor.
    if (!campoArquivo || !resumoArquivo) {
        return;
    }

    campoArquivo.addEventListener("change", () => {
        const arquivo = campoArquivo.files?.[0];

        if (!arquivo) {
            resumoArquivo.textContent = "Nenhum arquivo escolhido.";
            return;
        }

        const tamanhoEmMb = arquivo.size / (1024 * 1024);
        const tamanhoFormatado = new Intl.NumberFormat("pt-BR", {
            maximumFractionDigits: 2,
        }).format(tamanhoEmMb);

        resumoArquivo.textContent = `${arquivo.name} (${tamanhoFormatado} MB)`;
    });
})();
