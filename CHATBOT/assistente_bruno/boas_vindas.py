"""Mensagens ao cliente: português com acento, sem asterisco, uma pergunta por vez."""

APRESENTACAO = (
    "Olá, seja bem-vindo à BrunoDev ✨\n\n"
    "Eu sou o atendente inteligente do Bruno. Ajudo pequenos negócios a vender mais com site profissional, WhatsApp inteligente e campanhas no Meta Ads.\n\n"
    "Como posso te ajudar hoje?\n\n"
    "➡️ 1. 🌐 Site profissional\n"
    "➡️ 2. 💬 Atendente + IA no WhatsApp\n"
    "➡️ 3. 📣 Anunciar no Meta Ads\n"
    "➡️ 4. 👤 Falar com o Bruno"
)

RODAPE = "↩️ Digite menu a qualquer momento para voltar e escolher outra opção."


def com_rodape(texto):
    texto = (texto or "").rstrip()
    if RODAPE in texto or texto == APRESENTACAO:
        return texto
    return f"{texto}\n\n{RODAPE}"


class BoasVindas:
    def menu(self):
        return APRESENTACAO

    def boas_vindas_primeira_vez(self):
        return APRESENTACAO

    def boas_vindas_retorno(self):
        return APRESENTACAO

    def mensagem_menu(self):
        return APRESENTACAO


boas_vindas = BoasVindas()
