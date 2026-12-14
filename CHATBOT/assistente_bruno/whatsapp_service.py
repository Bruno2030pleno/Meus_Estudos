"""Envio de mensagens pela WhatsApp Cloud API (Meta) — Assistente do Bruno."""
import requests
import config


class WhatsAppService:
    """Encapsula a Meta Cloud API. Facilita mock em teste."""

    API_URL = "https://graph.facebook.com/v21.0/{phone_number_id}/messages"

    def __init__(self, cfg=None, session=None):
        self.cfg = cfg or config.cfg
        self.session = session or requests

    def enviar_mensagem(self, telefone: str, texto: str) -> bool:
        if not self.cfg.whatsapp_api_token or not self.cfg.whatsapp_phone_number_id:
            return False
        url = self.API_URL.format(phone_number_id=self.cfg.whatsapp_phone_number_id)
        try:
            resposta = self.session.post(
                url,
                headers={"Authorization": f"Bearer {self.cfg.whatsapp_api_token}", "Content-Type": "application/json"},
                json={"messaging_product": "whatsapp", "to": "".join(c for c in telefone if c.isdigit()), "type": "text", "text": {"body": texto[:4096]}},
                timeout=15,
            )
            return resposta.status_code < 300
        except requests.RequestException:
            return False

    def avisar_bruno(self, texto: str) -> bool:
        """Avisa o Bruno no WhatsApp pessoal dele."""
        if not self.cfg.telefone_bruno or self.cfg.telefone_bruno == "PARA PREENCHER":
            return False
        return self.enviar_mensagem(self.cfg.telefone_bruno, texto)


whats = WhatsAppService()
whatsapp = whats
WhatsApp = WhatsAppService

def enviar_mensagem(telefone: str, texto: str) -> bool: return whats.enviar_mensagem(telefone, texto)
def avisar_bruno(texto: str) -> bool: return whats.avisar_bruno(texto)
