const campo = document.getElementById('nomeArquivo');
const botao = document.getElementById('botaoBuscar');
const mensagem = document.getElementById('mensagem');
const urlApiInput = document.getElementById('urlApi');

function mostrarMensagem(texto, tipo) {
    mensagem.textContent = texto;
    mensagem.className = tipo;
}

function baixarTexto(nomeArquivo, conteudo) {
    const blob = new Blob([conteudo], { type: 'text/plain;charset=utf-8' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = nomeArquivo;
    document.body.appendChild(link);
    link.click();
    link.remove();
    URL.revokeObjectURL(link.href);
}

async function buscarArquivo() {
    const nome = campo.value.trim();
    if (nome === '') {
        mostrarMensagem('Digite o nome do arquivo.', 'erro');
        return;
    }

    const base = urlApiInput.value.trim().replace(/\/$/, '');
    mostrarMensagem('Buscando...', '');

    try {
        const resposta = await fetch(`${base}/arquivos/${encodeURIComponent(nome)}`);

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

botao.addEventListener('click', buscarArquivo);
campo.addEventListener('keydown', (evento) => {
    if (evento.key === 'Enter') buscarArquivo();
});