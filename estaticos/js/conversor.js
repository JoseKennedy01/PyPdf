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

    const buscaFerramentas = document.getElementById("busca-ferramentas");
    const resultadoBuscaFerramentas = document.getElementById("resultado-busca-ferramentas");
    const filtrosFerramentas = [...document.querySelectorAll("[data-filtro-ferramentas]")];
    const linksAutenticacao = formulario?.querySelectorAll("[data-url-autenticacao]") || [];

    function atualizarDestinoDepoisDoLogin() {
        if (!formulario || !campoTipo || linksAutenticacao.length === 0) return;

        const destino = new URL(formulario.action, window.location.origin);
        if (campoTipo.value) {
            destino.searchParams.set("tipo_conversao", campoTipo.value);
            destino.searchParams.set("retomar", "1");
            if (campoTipo.value === "pdf_para_word" && campoModoPdfWord?.value) {
                destino.searchParams.set("modo_pdf_word", campoModoPdfWord.value);
            }
        }

        for (const link of linksAutenticacao) {
            const urlAutenticacao = new URL(link.dataset.urlAutenticacao, window.location.origin);
            urlAutenticacao.searchParams.set("next", `${destino.pathname}${destino.search}`);
            link.href = urlAutenticacao.href;
        }
    }

    atualizarDestinoDepoisDoLogin();

    if (buscaFerramentas && resultadoBuscaFerramentas) {
        const cartoesFerramentas = [...document.querySelectorAll(".inicio__recurso")];
        const secoesFerramentas = [...document.querySelectorAll(".inicio__recursos")];
        const gruposFerramentas = [...document.querySelectorAll("[data-grupo-ferramentas]")];
        const titulosGrupos = [...document.querySelectorAll(".inicio__grupo-titulo")];
        let filtroAtivo = "todas";

        function atualizarFerramentasVisiveis() {
            const consulta = buscaFerramentas.value.trim().toLocaleLowerCase("pt-BR");
            let quantidadeVisivel = 0;

            for (const cartao of cartoesFerramentas) {
                const correspondeAoTexto = cartao.textContent.toLocaleLowerCase("pt-BR").includes(consulta);
                const correspondeAoFiltro = filtroAtivo === "todas"
                    || cartao.dataset.categoriaFerramenta === filtroAtivo;
                const corresponde = correspondeAoTexto && correspondeAoFiltro;
                cartao.hidden = !corresponde;
                quantidadeVisivel += Number(corresponde);
            }

            for (let indice = 0; indice < gruposFerramentas.length; indice += 1) {
                const grupoVisivel = [...gruposFerramentas[indice].children].some((cartao) => !cartao.hidden);
                gruposFerramentas[indice].hidden = !grupoVisivel;
                if (titulosGrupos[indice]) titulosGrupos[indice].hidden = !grupoVisivel;
            }

            for (const secao of secoesFerramentas) {
                const cartoesDaSecao = [...secao.querySelectorAll(".inicio__recurso")];
                secao.hidden = cartoesDaSecao.length > 0
                    && !cartoesDaSecao.some((cartao) => !cartao.hidden);
            }

            resultadoBuscaFerramentas.textContent = quantidadeVisivel === 0
                ? "Nenhuma ferramenta corresponde à busca. Tente outro termo."
                : `${quantidadeVisivel} ${quantidadeVisivel === 1 ? "ferramenta disponível" : "ferramentas disponíveis"}.`;
        }

        buscaFerramentas.addEventListener("input", atualizarFerramentasVisiveis);
        for (const botaoFiltro of filtrosFerramentas) {
            botaoFiltro.addEventListener("click", () => {
                filtroAtivo = botaoFiltro.dataset.filtroFerramentas;
                for (const outroFiltro of filtrosFerramentas) {
                    outroFiltro.setAttribute("aria-pressed", String(outroFiltro === botaoFiltro));
                }
                atualizarFerramentasVisiveis();
            });
        }
    }

    // Sai sem erro se este script for carregado fora da página de conversão.
    if (
        !formulario ||
        !campoTipo ||
        !campoModoPdfWord ||
        !opcoesPdfWord ||
        !campoArquivo ||
        !resumoArquivo ||
        !ajudaArquivo ||
        !erroNavegador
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
        resumoArquivo.classList.toggle("resumo-arquivo--selecionado", Boolean(arquivo));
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
            pdf_para_jpg: "PDF",
            png_para_pdf: "PNG",
            jpg_para_pdf: "JPG (.jpg ou .jpeg)",
            pdf_para_word: "PDF",
            word_para_pdf: "Word (.docx)",
        }[campoTipo.value];

        if (extensaoEsperada === "PDF") {
            campoArquivo.accept = ".pdf,application/pdf";
            ajudaArquivo.textContent = "Selecione um PDF de até 15 páginas. Limite de 15 MB por arquivo.";
        } else if (extensaoEsperada === "JPG (.jpg ou .jpeg)") {
            campoArquivo.accept = ".jpg,.jpeg,image/jpeg";
            ajudaArquivo.textContent = "Selecione uma imagem JPG. Limite de 15 MB por arquivo.";
        } else if (extensaoEsperada === "PNG") {
            campoArquivo.accept = ".png,image/png";
            ajudaArquivo.textContent = "Selecione uma imagem PNG. Limite de 15 MB por arquivo.";
        } else if (extensaoEsperada === "Word (.docx)") {
            campoArquivo.accept = ".docx,application/vnd.openxmlformats-officedocument.wordprocessingml.document";
            ajudaArquivo.textContent = "Selecione um documento Word .docx. Limite de 15 MB por arquivo.";
        } else {
            campoArquivo.accept = ".pdf,.png,.jpg,.jpeg,.docx,application/pdf,image/png,image/jpeg,application/vnd.openxmlformats-officedocument.wordprocessingml.document";
            ajudaArquivo.textContent = "Aceita PDF, PNG, JPG ou Word .docx. Limite de 15 MB por arquivo; PDFs podem ter até 15 páginas.";
        }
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
            pdf_para_jpg: "pdf",
            png_para_pdf: "png",
            jpg_para_pdf: "jpg",
            pdf_para_word: "pdf",
            word_para_pdf: "docx",
        }[campoTipo.value];

        const extensaoCorreta = campoTipo.value === "jpg_para_pdf"
            ? ["jpg", "jpeg"].includes(extensao)
            : extensao === extensaoEsperada;

        if (extensaoEsperada && !extensaoCorreta) {
            const formatoEsperado = campoTipo.value === "jpg_para_pdf" ? "JPG" : extensaoEsperada.toUpperCase();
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
        erroNavegador.classList.remove("erro-campo-conversor--feedback");
        void erroNavegador.offsetWidth;
        erroNavegador.classList.add("erro-campo-conversor--feedback");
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
        erroNavegador.classList.remove("erro-campo-conversor--feedback");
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
        atualizarDestinoDepoisDoLogin();
        if (campoArquivo.files?.[0]) {
            validarEExibirErro();
        } else {
            limparErroNavegador();
        }
    });

    campoModoPdfWord.addEventListener("change", atualizarDestinoDepoisDoLogin);

    formulario.addEventListener("submit", (evento) => {
        if (!validarEExibirErro()) {
            evento.preventDefault();
            const arquivo = campoArquivo.files?.[0] || null;
            const problema = validarSelecao(arquivo);
            (problema?.campos[0] || campoArquivo).focus();
            return;
        }

        // O servidor valida o arquivo e retorna o resultado como download direto.
        if (estadoProcessamento) {
            estadoProcessamento.textContent =
                "Arquivo enviado. O download começará quando a conversão terminar.";
            estadoProcessamento.hidden = false;
        }
    });

    atualizarFormatoAceito();
    atualizarDestinoDepoisDoLogin();
})();
