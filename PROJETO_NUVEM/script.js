const URL_API = 'http://127.0.0.1:8000';

const campo = document.getElementById('nomeArquivo');
const botao = document.getElementById('botaoBuscar');
const mensagem = document.getElementById('mensagem');
const nomeUpload = document.getElementById('nomeUpload');
const conteudoUpload = document.getElementById('conteudoUpload');
const botaoEnviar = document.getElementById('botaoEnviar');
const listaArquivos = document.getElementById('listaArquivos');
const listaVazia = document.getElementById('listaVazia');

function mostrarMensagem(texto, tipo) {
    mensagem.textContent = texto;
    mensagem.className = tipo;
}

function baixarTexto(nomeArquivo, conteudo) {
    const blob = new Blob([conteudo], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.download = nomeArquivo;
    document.body.appendChild(link);
    link.click();
    link.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
}

async function buscarArquivo(nomeInformado) {
    const nome = (nomeInformado || campo.value).trim();
    if (nome === '') {
        mostrarMensagem('Digite o nome do arquivo.', 'erro');
        return;
    }

    mostrarMensagem('Buscando...', '');

    try {
        const resposta = await fetch(`${URL_API}/arquivos/${encodeURIComponent(nome)}`);

        if (resposta.status === 404) {
            mostrarMensagem('Arquivo não encontrado no banco.', 'erro');
            return;
        }
        if (!resposta.ok) {
            throw new Error(`Status ${resposta.status}`);
        }

        const dados = await resposta.json();
        baixarTexto(dados.nome_arquivo, dados.conteudo);
        mostrarMensagem(`Arquivo "${dados.nome_arquivo}" baixado.`, 'sucesso');
    } catch (erro) {
        mostrarMensagem('Não foi possível falar com a API. Verifique se ela está rodando.', 'erro');
    }
}

async function listarArquivos() {
    try {
        const resposta = await fetch(`${URL_API}/arquivos`);
        if (!resposta.ok) {
            throw new Error(`Status ${resposta.status}`);
        }
        const arquivos = await resposta.json();

        listaArquivos.innerHTML = '';
        listaVazia.style.display = arquivos.length === 0 ? 'block' : 'none';

        for (const arquivo of arquivos) {
            const item = document.createElement('li');
            const botaoItem = document.createElement('button');
            botaoItem.type = 'button';
            botaoItem.textContent = arquivo.nome_arquivo;
            botaoItem.addEventListener('click', () => buscarArquivo(arquivo.nome_arquivo));
            item.appendChild(botaoItem);
            listaArquivos.appendChild(item);
        }
    } catch (erro) {
        listaVazia.style.display = 'block';
        listaVazia.textContent = 'Não foi possível carregar a lista.';
    }
}

async function enviarArquivo() {
    const nome = nomeUpload.value.trim();
    if (nome === '') {
        mostrarMensagem('Digite o nome do arquivo para enviar.', 'erro');
        return;
    }

    mostrarMensagem('Enviando...', '');

    try {
        const resposta = await fetch(`${URL_API}/arquivos`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ nome_arquivo: nome, conteudo: conteudoUpload.value }),
        });

        if (resposta.status === 409) {
            mostrarMensagem('Já existe um arquivo com esse nome.', 'erro');
            return;
        }
        if (resposta.status === 422) {
            mostrarMensagem('Nome de arquivo inválido.', 'erro');
            return;
        }
        if (!resposta.ok) {
            throw new Error(`Status ${resposta.status}`);
        }

        mostrarMensagem(`Arquivo "${nome}" enviado.`, 'sucesso');
        nomeUpload.value = '';
        conteudoUpload.value = '';
        await listarArquivos();
    } catch (erro) {
        mostrarMensagem('Não foi possível falar com a API. Verifique se ela está rodando.', 'erro');
    }
}

botao.addEventListener('click', () => buscarArquivo());
campo.addEventListener('keydown', (evento) => {
    if (evento.key === 'Enter') buscarArquivo();
});
botaoEnviar.addEventListener('click', enviarArquivo);

listarArquivos();
