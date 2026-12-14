"""OpenAI só interpreta texto livre e extrai dados. Nunca grava, nunca inventa preço, prazo ou horário."""
import json
from openai import OpenAI
import config
from logger import logger

CAMPOS = ("interesse", "ramo", "cidade", "presenca_atual", "objetivo", "destino",
          "faixa_investimento", "dia", "periodo", "assunto", "nome")
INTERESSES = ("site_profissional", "atendente_whatsapp", "meta_ads", "falar_com_bruno")


def _vazio():
    return {"intencao": "desconhecido", "interesse": "", **{c: "" for c in CAMPOS[1:]}}


class AIService:
    def __init__(self, cfg=None, client_factory=None):
        self.cfg = cfg or config.cfg
        self._factory = client_factory or (lambda key: OpenAI(api_key=key, timeout=8.0, max_retries=0))

    def interpretar_mensagem(self, texto, contexto=None):
        if not self.cfg.openai_api_key:
            logger.info("OpenAI sem chave configurada, usando menu fixo")
            return _vazio()
        prompt = (
            "Você interpreta mensagens de clientes da BrunoDev e responde somente JSON. "
            "Extraia sem inventar nada: interesse (site_profissional, atendente_whatsapp, meta_ads, falar_com_bruno ou vazio), "
            "ramo, cidade, presenca_atual, objetivo, destino, faixa_investimento, dia, periodo (manha, tarde ou noite), assunto e nome. "
            "Nunca informe preço, prazo, horário, disponibilidade ou resultado de campanha. "
            "Se não estiver claro, deixe os campos vazios."
        )
        if contexto:
            prompt += f" Contexto já conhecido, não repita perguntas sobre ele: {json.dumps(contexto, ensure_ascii=False)[:800]}"
        try:
            client = self._factory(self.cfg.openai_api_key)
            resp = client.chat.completions.create(
                model=self.cfg.openai_model, response_format={"type": "json_object"}, temperature=0,
                messages=[{"role": "system", "content": prompt}, {"role": "user", "content": (texto or "")[:1000]}])
            dados = json.loads(resp.choices[0].message.content or "{}")
        except Exception as exc:
            logger.warning("OpenAI falhou (%s), usando menu fixo", type(exc).__name__)
            return _vazio()
        saida = _vazio()
        interesse = str(dados.get("interesse") or dados.get("intencao") or "")
        if interesse in INTERESSES:
            saida["interesse"] = interesse
            saida["intencao"] = interesse
        for campo in CAMPOS[1:]:
            valor = dados.get(campo)
            if valor:
                saida[campo] = str(valor)[:120]
        if saida["periodo"] not in ("manha", "tarde", "noite", ""):
            saida["periodo"] = ""
        return saida


ia = AIService()
ai = ia


def interpretar_mensagem(texto, contexto=None):
    return ia.interpretar_mensagem(texto, contexto)
