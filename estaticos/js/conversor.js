// Dá retorno rápido no navegador; o servidor continua fazendo a validação real.
(() => {
    const formulario = document.getElementById("formulario-conversao");
    const campoTipo = formulario?.querySelector("select[name='tipo_conversao']");
    const campoModoPdfWord = formulario?.querySelector("select[name='modo_pdf_word']");
    const opcoesPdfWord = document.getElementById("campo-modo-pdf-word");
    const campoArquivo = formulario?.querySelector("input[name='arquivo']");
    const resumoArquivo = document.getElementById("resumo-arquivo");
    const ajudaArquivo = document.getElementById("ajuda-arquivo");
    const erroNavegador = document.getElementById("erro-validacao-navegador");
    const estadoProcessamento = document.getElementById("estado-processamento");

    // Sai sem erro se este script for carregado fora da página de conversão.
    if (
        !formulario ||
        !campoTipo ||
        !campoModoPdfWord ||
        !opcoesPdfWord ||
        !campoArquivo ||
        !resumoArquivo ||
        !ajudaArquivo ||
        !erroNavegador ||
        !estadoProcessamento
    ) {
        return;
    }

    const TAMANHO_MAXIMO_BYTES = 15 * 1024 * 1024;
    const ID_ERRO_NAVEGADOR = erroNavegador.id;
    const camposRelacionados = [campoTipo, campoArquivo];
    const estadoInicialAtributos = new Map(
        camposRelacionados.map((campo) => [
            campo,
            {
                descricao: campo.getAttribute("aria-describedby"),
                invalido: campo.getAttribute("aria-invalid"),
            },
        ]),
    );

    function atualizarResumo(arquivo) {
        if (!arquivo) {
            resumoArquivo.textContent = "Nenhum arquivo escolhido.";
            return;
        }

        const tamanhoEmMb = arquivo.size / (1024 * 1024);
        const tamanhoFormatado = new Intl.NumberFormat("pt-BR", {
            maximumFractionDigits: 2,
        }).format(tamanhoEmMb);

        // textContent trata o nome do arquivo como texto, nunca como HTML.
        resumoArquivo.textContent = `${arquivo.name} (${tamanhoFormatado} MB)`;
    }

    function atualizarFormatoAceito() {
        opcoesPdfWord.hidden = campoTipo.value !== "pdf_para_word";
        const extensaoEsperada = {
            pdf_para_png: "PDF",
            png_para_pdf: "PNG",
            pdf_para_word: "PDF",
            word_para_pdf: "Word (.docx)",
        }[campoTipo.value];

        if (extensaoEsperada === "PDF") {
            campoArquivo.accept = ".pdf,application/pdf";
            ajudaArquivo.textContent = "Selecione um PDF. Limite de 15 MB por arquivo.";
        } else if (extensaoEsperada === "PNG") {
            campoArquivo.accept = ".png,image/png";
            ajudaArquivo.textContent = "Selecione uma imagem PNG. Limite de 15 MB por arquivo.";
        } else if (extensaoEsperada === "Word (.docx)") {
            campoArquivo.accept = ".docx,application/vnd.openxmlformats-officedocument.wordprocessingml.document";
            ajudaArquivo.textContent = "Selecione um documento Word .docx. Limite de 15 MB por arquivo.";
        } else {
            campoArquivo.accept = ".pdf,.png,.docx,application/pdf,image/png,application/vnd.openxmlformats-officedocument.wordprocessingml.document";
            ajudaArquivo.textContent = "Aceita PDF, PNG ou Word .docx. Limite de 15 MB por arquivo.";
        }
    }

    function redirecionarParaLogin() {
        const urlConversor = new URL(
            formulario.dataset.urlConversor || formulario.action,
            window.location.origin,
        );
        urlConversor.searchParams.set("tipo_conversao", campoTipo.value);
        urlConversor.searchParams.set("modo_pdf_word", campoModoPdfWord.value || "preservar_visual");
        urlConversor.searchParams.set("retomar", "1");

        const urlLogin = new URL(formulario.dataset.urlLogin, window.location.origin);
        urlLogin.searchParams.set("next", `${urlConversor.pathname}${urlConversor.search}`);

        estadoProcessamento.textContent =
            "Entre para continuar. O formato e o modo escolhidos serão mantidos; depois, selecione o arquivo novamente.";
        estadoProcessamento.hidden = false;
        window.location.assign(urlLogin.toString());
    }

    function validarSelecao(arquivo) {
        if (!campoTipo.value) {
            return {
                mensagem: "Selecione o tipo de conversão.",
                campos: [campoTipo],
            };
        }

        if (!arquivo) {
            return {
                mensagem: "Selecione um arquivo para converter.",
                campos: [campoArquivo],
            };
        }

        if (arquivo.size === 0) {
            return {
                mensagem: "O arquivo está vazio. Escolha outro arquivo.",
                campos: [campoArquivo],
            };
        }

        if (arquivo.size > TAMANHO_MAXIMO_BYTES) {
            return {
                mensagem: "O arquivo ultrapassa o limite de 15 MB. Escolha um menor.",
                campos: [campoArquivo],
            };
        }

        const extensao = arquivo.name.split(".").pop()?.toLowerCase();
        const extensaoEsperada = {
            pdf_para_png: "pdf",
            png_para_pdf: "png",
            pdf_para_word: "pdf",
            word_para_pdf: "docx",
        }[campoTipo.value];

        if (extensaoEsperada && extensao !== extensaoEsperada) {
            const formatoEsperado = extensaoEsperada.toUpperCase();
            return {
                mensagem: `Esta conversão precisa de um arquivo ${formatoEsperado}. Escolha o arquivo correspondente.`,
                campos: [campoTipo, campoArquivo],
            };
        }

        return null;
    }

    function restaurarAtributo(campo, nome, valor) {
        if (valor === null) {
            campo.removeAttribute(nome);
        } else {
            campo.setAttribute(nome, valor);
        }
    }

    function mostrarErro(mensagem, campos) {
        erroNavegador.textContent = mensagem;
        erroNavegador.hidden = false;

        for (const campo of camposRelacionados) {
            const estadoInicial = estadoInicialAtributos.get(campo);
            const idsDescricao = new Set(
                (estadoInicial.descricao || "").split(/\s+/).filter(Boolean),
            );

            if (campos.includes(campo)) {
                idsDescricao.add(ID_ERRO_NAVEGADOR);
                campo.setAttribute("aria-invalid", "true");
            } else {
                restaurarAtributo(campo, "aria-invalid", estadoInicial.invalido);
            }

            if (idsDescricao.size > 0) {
                campo.setAttribute("aria-describedby", [...idsDescricao].join(" "));
            } else {
                campo.removeAttribute("aria-describedby");
            }
        }
    }

    function limparErroNavegador() {
        erroNavegador.textContent = "";
        erroNavegador.hidden = true;

        for (const campo of camposRelacionados) {
            const estadoInicial = estadoInicialAtributos.get(campo);
            restaurarAtributo(campo, "aria-describedby", estadoInicial.descricao);
            restaurarAtributo(campo, "aria-invalid", estadoInicial.invalido);
        }
    }

    function validarEExibirErro() {
        const arquivo = campoArquivo.files?.[0] || null;
        const problema = validarSelecao(arquivo);

        if (problema) {
            mostrarErro(problema.mensagem, problema.campos);
            return false;
        }

        limparErroNavegador();
        return true;
    }

    campoArquivo.addEventListener("change", () => {
        const arquivo = campoArquivo.files?.[0] || null;
        atualizarResumo(arquivo);

        if (arquivo) {
            validarEExibirErro();
        } else {
            limparErroNavegador();
        }
    });

    campoTipo.addEventListener("change", () => {
        atualizarFormatoAceito();
        if (campoArquivo.files?.[0]) {
            validarEExibirErro();
        } else {
            limparErroNavegador();
        }
    });

    formulario.addEventListener("submit", (evento) => {
        if (!validarEExibirErro()) {
            evento.preventDefault();
            const arquivo = campoArquivo.files?.[0] || null;
            const problema = validarSelecao(arquivo);
            (problema?.campos[0] || campoArquivo).focus();
            return;
        }

        if (formulario.dataset.autenticado !== "true") {
            evento.preventDefault();
            redirecionarParaLogin();
            return;
        }

        // A rota retorna um download direto, sem uma página de progresso.
        estadoProcessamento.textContent =
            "Solicitação enviada. O download aparecerá no navegador quando a conversão terminar.";
        estadoProcessamento.hidden = false;
    });

    atualizarFormatoAceito();
})();
