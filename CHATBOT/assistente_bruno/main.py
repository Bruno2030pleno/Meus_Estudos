"""FastAPI BrunoDev: webhook Meta + /health. Responde rápido e processa em segundo plano."""
import asyncio

from fastapi import BackgroundTasks, FastAPI, Query, Request
from fastapi.responses import PlainTextResponse

import config
from agenda_service import AgendaService
from ai_service import AIService
from boas_vindas import BoasVindas
from conversation_service import ConversationService
from database import BancoDeDados
from logger import logger
from whatsapp_service import WhatsAppService

banco = BancoDeDados()
agenda = AgendaService(banco=banco)
ia = AIService()
whats = WhatsAppService()
mensagens = BoasVindas()
conversa = ConversationService(agenda=agenda, ia=ia, banco=banco, whats=whats, mensagens=mensagens)
app = FastAPI(title="BrunoDev Atendente - WhatsApp")


@app.on_event("startup")
async def startup():
    banco.init_db()
    asyncio.create_task(_loop_inatividade())


async def _loop_inatividade():
    while True:
        await asyncio.sleep(10)
        try:
            conversa.verificar_inatividade()
        except Exception as exc:
            logger.warning("verificacao de inatividade falhou (%s)", type(exc).__name__)


@app.get("/health")
def health():
    return {"status": "ok", "assistente": config.ASSISTENTE_NOME, "empresa": config.EMPRESA_NOME, "bruno": config.NOME_BRUNO}


@app.get("/webhook")
def verificar(hub_mode: str = Query("", alias="hub.mode"), hub_verify_token: str = Query("", alias="hub.verify_token"), hub_challenge: str = Query("", alias="hub.challenge")):
    if hub_mode == "subscribe" and hub_verify_token == config.WHATSAPP_VERIFY_TOKEN:
        return PlainTextResponse(hub_challenge)
    return PlainTextResponse("token invalido", status_code=403)


@app.post("/webhook")
async def receber(request: Request, background: BackgroundTasks):
    payload = await request.json()
    for entry in payload.get("entry", []):
        for change in entry.get("changes", []):
            for mensagem in change.get("value", {}).get("messages", []):
                background.add_task(_processar, mensagem)
    return {"status": "ok"}


def _processar(mensagem: dict):
    if mensagem.get("type") != "text":
        return
    mid = mensagem.get("id", "")
    tel = mensagem.get("from", "")
    txt = mensagem.get("text", {}).get("body", "")
    if not tel or not txt:
        return
    if mid and not banco.tentar_marcar_processada(mid, tel):
        logger.info("mensagem duplicada ignorada tel ****%s", tel[-4:])
        return
    try:
        resposta = conversa.processar(tel, txt)
    except Exception as exc:
        logger.warning("processar conversa falhou (%s)", type(exc).__name__)
        from boas_vindas import APRESENTACAO
        resposta = APRESENTACAO
    if resposta:
        whats.enviar_mensagem(tel, resposta)
