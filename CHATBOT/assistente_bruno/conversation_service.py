"""Motor de conversa por camadas.

O Python controla o fluxo, valida respostas e grava no MySQL.
A IA só interpreta texto livre e extrai dados; nunca grava e nunca inventa valor.
Sem IA, o menu fixo continua respondendo.
"""
import re
import time
from datetime import date, datetime, timedelta

import agenda_service
import ai_service
import boas_vindas
import config
import database
import whatsapp_service
from boas_vindas import APRESENTACAO, RODAPE, com_rodape
from logger import logger

MENU_MAP = {"1": "site_profissional", "2": "atendente_whatsapp", "3": "meta_ads", "4": "falar_com_bruno"}
ROTULOS = {
    "site_profissional": "Site profissional",
    "atendente_whatsapp": "Atendente + IA no WhatsApp",
    "meta_ads": "Meta Ads",
    "falar_com_bruno": "Falar com o Bruno",
}
DIAS_CURTO = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]
SAUDACOES = {"oi", "ola", "bom dia", "boa tarde", "boa noite", "eae", "opa", "oie"}
MENU_PALAVRAS = {"menu", "voltar", "inicio"}
PRECO_TERMOS = ("preco", "custa", "custo", "valor", "quanto custa", "orcamento")
ETAPAS_FINAIS = {"inicio", "concluido", "sessao_encerrada", "aguardando_retomada"}

# Cada passo: chave salva em dados, pergunta, tipo e opções quando for escolha.
FLOWS = {
    "site_profissional": [
        {"chave": "ramo", "tipo": "texto",
         "pergunta": "Perfeito. Vou recolher algumas informações rápidas para o Bruno montar o seu orçamento, sem compromisso.\n\n💼 Qual é o ramo do seu negócio?"},
        {"chave": "cidade", "tipo": "texto", "pergunta": "📍 Qual é a sua cidade?"},
        {"chave": "presenca", "tipo": "escolha", "pergunta": "📲 Hoje, como o seu negócio aparece na internet?",
         "opcoes": ["Tenho Instagram", "Tenho site", "Ainda não tenho nenhum"]},
        {"chave": "objetivo", "tipo": "escolha", "pergunta": "🎯 Qual é o objetivo principal do site?",
         "opcoes": ["Receber pedidos no WhatsApp", "Apresentar meu trabalho", "Vender produtos ou serviços", "Outro objetivo"]},
        {"chave": "nome", "tipo": "texto", "pergunta": "👤 Qual é o seu nome?"},
    ],
    "atendente_whatsapp": [
        {"chave": "ramo", "tipo": "texto",
         "pergunta": "Que bom. Você já está falando com um atendente agora, e é assim que o seu cliente seria atendido: resposta na hora, conversa natural e pedido organizado, mesmo quando você estiver ocupado.\n\n💼 Qual é o ramo do seu negócio?"},
        {"chave": "cidade", "tipo": "texto", "pergunta": "📍 Qual é a sua cidade?"},
        {"chave": "tipo_atendimento", "tipo": "escolha", "pergunta": "💬 Que tipo de atendimento você mais precisa?",
         "opcoes": ["Agendar horário", "Vender produtos ou serviços", "Tirar dúvidas e passar orçamento", "Um pouco de tudo"]},
        {"chave": "dor", "tipo": "escolha", "pergunta": "🤔 Qual é a sua maior dificuldade hoje no atendimento?",
         "opcoes": ["Demoro pra responder", "Perco cliente fora do horário", "Fico preso no celular o dia todo", "As conversas ficam bagunçadas"]},
        {"chave": "nome", "tipo": "texto", "pergunta": "👤 Qual é o seu nome?"},
    ],
    "meta_ads": [
        {"chave": "destino", "tipo": "escolha",
         "pergunta": "Ótima escolha. Esse é o pacote completo da BrunoDev: site, Atendente + IA e campanha trabalhando juntos para trazer clientes.\n\n📣 Para onde você quer atrair esses clientes?",
         "opcoes": ["Pro meu WhatsApp", "Pro meu site", "Pro meu Instagram", "Ainda não sei"]},
        {"chave": "ramo", "tipo": "texto", "pergunta": "💼 Qual é o ramo do seu negócio?"},
        {"chave": "cidade", "tipo": "texto", "pergunta": "📍 Em qual cidade você quer atrair clientes?"},
        {"chave": "presenca", "tipo": "escolha", "pergunta": "📲 Hoje, o que o seu negócio já tem?",
         "opcoes": ["Tenho os dois", "Só Instagram", "Só site", "Ainda não tenho nenhum"]},
        {"chave": "faixa_investimento", "tipo": "escolha", "pergunta": "💰 Qual faixa de investimento mensal em anúncios você imagina?",
         "opcoes": ["Até R$ 50", "De R$ 50 a R$ 100", "De R$ 100 a R$ 200", "Ainda não sei"]},
        {"chave": "nome", "tipo": "texto", "pergunta": "👤 Qual é o seu nome?"},
    ],
    "falar_com_bruno": [
        {"chave": "dia", "tipo": "dias", "pergunta": ""},
        {"chave": "periodo", "tipo": "escolha", "pergunta": "🕐 Qual período funciona melhor para você?",
         "opcoes": ["Manhã", "Tarde", "Noite"], "valores": ["manha", "tarde", "noite"]},
        {"chave": "assunto", "tipo": "escolha", "pergunta": "💬 Sobre o que você quer conversar?",
         "opcoes": ["Site profissional", "Atendente + IA no WhatsApp", "Anunciar no Meta Ads", "Outro assunto"]},
        {"chave": "nome", "tipo": "texto", "pergunta": "👤 Qual é o seu nome?"},
    ],
}
# Ordem em que os dados extraídos pela IA entram em cada fluxo.
CHAVE_IA = {"presenca_atual": "presenca", "interesse": "servico"}


def _norm(texto):
    return agenda_service.normalizar(texto or "")


def _digitos(texto):
    return "".join(c for c in (texto or "") if c.isdigit())


def dias_uteis(limite=4, hoje=None):
    dias, dia = [], (hoje or date.today())
    while len(dias) < limite:
        if dia.weekday() < 5:
            dias.append(dia)
        dia += timedelta(days=1)
    return dias


def _pergunta(passo, dados):
    if passo["tipo"] == "dias":
        dias = dias_uteis()
        dados["dias_oferecidos"] = [d.isoformat() for d in dias]
        linhas = ["👤 Falar com o Bruno", "",
                  "Posso agendar uma conversa rápida com o Bruno, sem compromisso.", "",
                  "📅 Escolha o melhor dia:", ""]
        for i, d in enumerate(dias, 1):
            linhas.append(f"➡️ {i}. {DIAS_CURTO[d.weekday()]}, {d.strftime('%d/%m')}")
        return "\n".join(linhas)
    if passo["tipo"] == "escolha":
        linhas = [passo["pergunta"], ""]
        for i, op in enumerate(passo["opcoes"], 1):
            linhas.append(f"➡️ {i}. {op}")
        return "\n".join(linhas)
    return passo["pergunta"]


def _formatar_dia(iso):
    try:
        d = date.fromisoformat(str(iso)[:10])
        return f"{DIAS_CURTO[d.weekday()]}, {d.strftime('%d/%m/%Y')}"
    except ValueError:
        return str(iso)


PERIODO_ROTULO = {"manha": "Manhã", "tarde": "Tarde", "noite": "Noite"}

RAMOS_CONHECIDOS = ("barbearia", "loja", "clinica", "clínica", "restaurante", "salao", "salão", "academia",
                    "padaria", "oficina", "lanchonete", "pizzaria", "farmacia", "farmácia", "confeitaria",
                    "petshop", "pet shop", "imobiliaria", "imobiliária", "advocacia", "consultorio", "consultório")


def extrair_local(texto):
    """Extração simples e determinística. Roda antes da IA e evita chamada desnecessária."""
    norm = _norm(texto)
    bruto = (texto or "").strip()
    saida = {}
    if any(t in norm for t in ("meta ads", "anunciar", "anuncio", "anuncios", "campanha", "trafego", "divulgar")):
        saida["interesse"] = "meta_ads"
    elif any(t in norm for t in ("atendente", "chatbot", "atendimento automatico", "whatsapp inteligente")):
        saida["interesse"] = "atendente_whatsapp"
    elif "site" in norm or "pagina web" in norm:
        saida["interesse"] = "site_profissional"
    if any(t in norm for t in ("falar com o bruno", "falar com bruno", "falar com um humano", "atendente humano", "agendar conversa", "marcar conversa")):
        saida["interesse"] = "falar_com_bruno"
    m = re.search(r"(?:me chamo|meu nome e|meu nome é|sou o|sou a)\s+([A-Za-zÀ-ú]+)", bruto, re.I)
    if m and _norm(m.group(1)) not in ("barbearia", "loja"):
        saida["nome"] = m.group(1)
    for ramo in RAMOS_CONHECIDOS:
        if _norm(ramo) in norm:
            saida["ramo"] = ramo
            break
    m = re.search(r"(?:cidade de|sou de|moro em|fica em|em)\s+([A-ZÀ-Ú][a-zà-ú]+(?:\s(?:de|da|do)\s[A-ZÀ-Úa-zà-ú]+|\s[A-ZÀ-Ú][a-zà-ú]+)?)\s*$", bruto)
    if m and "cidade" not in saida:
        cand = m.group(1).strip()
        if _norm(cand) not in ("whatsapp", "instagram") and len(cand) >= 3:
            saida["cidade"] = cand
    if "amanha" in norm:
        saida["dia"] = (date.today() + timedelta(days=1)).isoformat()
    if "hoje" in norm:
        saida["dia"] = date.today().isoformat()
    for periodo in ("manha", "tarde", "noite"):
        if periodo in norm:
            saida["periodo"] = periodo
    if "instagram" in norm and "site" in norm:
        saida["presenca_atual"] = "Tenho os dois"
    elif "instagram" in norm:
        saida["presenca_atual"] = "Instagram"
    return saida


class ConversationService:
    def __init__(self, cfg=None, agenda=None, ia=None, banco=None, whats=None, mensagens=None):
        self.cfg = cfg or config.cfg
        self.ia = ia or ai_service.ia
        self.banco = banco or database.banco
        self.whats = whats or whatsapp_service.whats

    # ---------- infraestrutura ----------
    def _eh_bruno(self, telefone):
        alvo = _digitos(getattr(self.cfg, "telefone_bruno", ""))
        return bool(alvo) and _digitos(telefone) == alvo

    def _salvar(self, telefone, etapa, dados):
        dados = dict(dados or {})
        dados["ultima_atividade"] = datetime.now().isoformat(timespec="seconds")
        try:
            self.banco.salvar_conversa(telefone, etapa, dados)
        except Exception as exc:
            logger.warning("salvar conversa falhou (%s)", type(exc).__name__)
        return dados

    def _carregar(self, telefone):
        try:
            return self.banco.carregar_conversa(telefone)
        except Exception as exc:
            logger.warning("carregar conversa falhou (%s)", type(exc).__name__)
            return "inicio", {}

    def _historico(self, telefone, direcao, texto):
        try:
            self.banco.registrar_historico(telefone, direcao, texto)
        except Exception:
            pass

    def processar(self, telefone, texto):
        inicio = time.time()
        resposta = self._processar(telefone, (texto or "").strip())
        self._historico(telefone, "recebida", texto)
        self._historico(telefone, "enviada", resposta)
        logger.info("conversa tel ****%s tempo=%.2fs", _digitos(telefone)[-4:], time.time() - inicio)
        return resposta

    processar_mensagem = processar

    # ---------- comandos do Bruno ----------
    def _comando_bruno(self, telefone, texto, norm):
        """Retorna a resposta se for comando interno do Bruno, ou None."""
        m = re.match(r"^confirmar\s+(\d+)\s+(\d{1,2}:\d{2})$", norm)
        eh_interno = bool(m) or norm in ("leads", "agendamentos", "resumo") or norm.startswith("conversa ")
        if not eh_interno:
            return None
        if not self._eh_bruno(telefone):
            return None  # outro número é cliente comum, sem acesso a dados de terceiros
        if m:
            return self._confirmar_agendamento(int(m.group(1)), m.group(2))
        if norm == "leads":
            try:
                leads = self.banco.leads_recentes(10)
            except Exception:
                leads = []
            if not leads:
                return "Nenhum lead encontrado."
            linhas = ["📋 Leads recentes", ""]
            for l in leads:
                linhas.append(f"➡️ Código {l.get('id')} · {ROTULOS.get(l.get('servico_interesse'), l.get('servico_interesse') or 'Interesse')} · {l.get('nome') or 'sem nome'} · {l.get('telefone')} · {l.get('status') or 'novo'}")
            return "\n".join(linhas)
        if norm == "agendamentos":
            try:
                ags = self.banco.agendamentos_conversa(20)
            except Exception:
                ags = []
            if not ags:
                return "Nenhum agendamento pendente ou confirmado."
            linhas = ["📅 Agendamentos", ""]
            for a in ags:
                quando = _formatar_dia(a.get("data")) if a.get("data") else "dia a definir"
                hora = a.get("horario_exato") or PERIODO_ROTULO.get(a.get("periodo"), a.get("periodo") or "")
                linhas.append(f"➡️ Código {a.get('id')} · {quando} · {hora} · {a.get('assunto') or 'Conversa'} · {a.get('nome') or 'sem nome'} · {a.get('telefone')} · {a.get('status')}")
            return "\n".join(linhas)
        if norm.startswith("conversa "):
            partes = norm.split()
            if len(partes) != 2 or not partes[1].isdigit():
                return "Use: CONVERSA CODIGO"
            codigo = int(partes[1])
            return self._resumo_conversa(codigo)
        # RESUMO
        try:
            r = self.banco.resumo_contagem(getattr(self.cfg, "resumo_dias", 7))
        except Exception:
            r = {}
        return ("📊 Resumo do período recente\n\n"
                f"➡️ Leads novos: {r.get('novos', 0)}\n"
                f"➡️ Pedidos de site: {r.get('site_profissional', 0)}\n"
                f"➡️ Interesse em Atendente + IA: {r.get('atendente_whatsapp', 0)}\n"
                f"➡️ Interesse em Meta Ads: {r.get('meta_ads', 0)}\n"
                f"➡️ Agendamentos: {r.get('agendamentos', 0)}")

    def _resumo_conversa(self, codigo):
        lead, ag = None, None
        try:
            for l in self.banco.leads_recentes(100):
                if int(l.get("id")) == codigo:
                    lead = l
                    break
        except Exception:
            pass
        try:
            ag = self.banco.buscar_agendamento_conversa(codigo)
        except Exception:
            pass
        if not lead and not ag:
            return f"Não encontrei conversa com o código {codigo}."
        tel = (lead or ag).get("telefone", "")
        linhas = [f"📋 Conversa código {codigo}", ""]
        if lead:
            linhas.append(f"Interesse: {ROTULOS.get(lead.get('servico_interesse'), lead.get('servico_interesse') or 'Interesse')}")
            linhas.append(f"Nome: {lead.get('nome') or 'não informado'}")
            linhas.append(f"Telefone: {lead.get('telefone')}")
            if lead.get("ramo"):
                linhas.append(f"Ramo: {lead['ramo']}")
            if lead.get("cidade"):
                linhas.append(f"Cidade: {lead['cidade']}")
            linhas.append(f"Status: {lead.get('status') or 'novo'}")
        if ag:
            linhas.append(f"Agendamento: {_formatar_dia(ag.get('data'))} · {ag.get('horario_exato') or PERIODO_ROTULO.get(ag.get('periodo'), '')} · {ag.get('assunto') or ''} · {ag.get('status')}")
        try:
            hist = self.banco.historico(tel, 10)
        except Exception:
            hist = []
        if hist:
            linhas += ["", "Últimas mensagens:"]
            for h in hist:
                linhas.append(f"{'Cliente' if h.get('direcao') == 'recebida' else 'Atendente'}: {(h.get('texto') or '')[:120]}")
        return "\n".join(linhas)

    def _confirmar_agendamento(self, codigo, horario_txt):
        try:
            hora = datetime.strptime(horario_txt, "%H:%M")
        except ValueError:
            return f"Horário inválido: {horario_txt}. Use o formato HH:MM, por exemplo 19:30."
        try:
            ag = self.banco.buscar_agendamento_conversa(codigo)
        except Exception:
            ag = None
        if not ag:
            return f"Não encontrei agendamento com o código {codigo}. Nada foi alterado."
        if ag.get("status") == "confirmado":
            return f"O agendamento {codigo} já está confirmado. Nada foi alterado."
        if ag.get("status") != "pendente":
            return f"O agendamento {codigo} não está pendente. Nada foi alterado."
        try:
            ok = self.banco.confirmar_agendamento_conversa(codigo, hora.strftime("%H:%M"))
        except Exception as exc:
            logger.warning("confirmar agendamento falhou (%s)", type(exc).__name__)
            ok = False
        if not ok:
            return f"Não consegui confirmar o agendamento {codigo}. Nada foi enviado ao cliente."
        nome = ag.get("nome") or ""
        texto_cliente = com_rodape(
            f"✅ Conversa confirmada\n\n"
            f"Olá{', ' + nome if nome else ''}. Sua conversa com o Bruno ficou confirmada.\n\n"
            f"📅 {_formatar_dia(ag.get('data'))}\n"
            f"🕐 {hora.strftime('%H:%M')}\n"
            f"💬 Assunto: {ag.get('assunto') or 'Conversa com o Bruno'}\n\n"
            "Qualquer imprevisto, é só chamar por aqui. Obrigado pela confiança na BrunoDev.")
        enviado = False
        try:
            enviado = bool(self.whats.enviar_mensagem(ag.get("telefone"), texto_cliente))
        except Exception as exc:
            logger.warning("confirmacao ao cliente falhou (%s)", type(exc).__name__)
        if enviado:
            self._historico(ag.get("telefone"), "enviada", texto_cliente)
            return f"Agendamento {codigo} confirmado para {hora.strftime('%H:%M')}. O cliente foi avisado neste número."
        return (f"Agendamento {codigo} confirmado e salvo, mas a mensagem ao cliente não foi entregue. "
                "Se a janela de 24 horas da Meta fechou, será necessário um modelo de mensagem utilitário aprovado para avisar o cliente.")

    # ---------- motor de fluxos ----------
    def _passo_atual(self, etapa, dados):
        if not etapa or ":" not in etapa:
            return None, None
        fluxo, chave = etapa.split(":", 1)
        for passo in FLOWS.get(fluxo, []):
            if passo["chave"] == chave:
                return fluxo, passo
        return fluxo, None

    def _proxima_pergunta(self, telefone, dados):
        fluxo = dados.get("servico")
        for passo in FLOWS.get(fluxo, []):
            if not dados.get(passo["chave"]):
                etapa = f"{fluxo}:{passo['chave']}"
                texto = _pergunta(passo, dados)
                self._salvar(telefone, etapa, dados)
                return com_rodape(texto)
        return self._fechar(telefone, dados)

    def _iniciar_fluxo(self, telefone, fluxo, dados, extra=None):
        dados = dict(dados or {})
        dados["servico"] = fluxo
        dados["ja_iniciou"] = True
        if extra:
            dados = self._mesclar(dados, extra, fluxo)
        self._sincronizar_lead(telefone, dados, criar=True)
        return self._proxima_pergunta(telefone, dados)

    def _rotulo(self, fluxo, chave, valor):
        valor = str(valor or "").strip()
        for passo in FLOWS.get(fluxo, []):
            if passo["chave"] == chave and passo["tipo"] in ("escolha", "dias"):
                opcoes = passo.get("opcoes", [])
                valores = passo.get("valores", opcoes)
                nvalor = _norm(valor)
                for op, val in zip(opcoes, valores):
                    if nvalor == _norm(val) or nvalor == _norm(op) or nvalor in _norm(op):
                        return val
                if chave in ("presenca", "objetivo", "destino", "faixa_investimento", "assunto", "tipo_atendimento", "dor"):
                    return valor
        return valor

    def _mesclar(self, dados, extra, fluxo=None):
        fluxo = fluxo or extra.get("interesse") or dados.get("servico") or ""
        mapa = {"ramo": "ramo", "cidade": "cidade", "nome": "nome", "presenca_atual": "presenca",
                "objetivo": "objetivo", "destino": "destino", "faixa_investimento": "faixa_investimento",
                "periodo": "periodo", "assunto": "assunto", "dia": "dia"}
        for origem, destino in mapa.items():
            valor = (extra or {}).get(origem)
            if not valor:
                continue
            if destino == "dia":
                valor = self._resolver_dia(str(valor))
                if not valor:
                    continue
            if destino in ("presenca", "objetivo", "destino", "faixa_investimento", "assunto", "periodo", "tipo_atendimento", "dor"):
                valor = self._rotulo(fluxo, destino, valor)
            dados[destino] = str(valor)[:160]
        return dados

    def _resolver_dia(self, valor):
        norm = _norm(valor)
        if "amanha" in norm:
            return (date.today() + timedelta(days=1)).isoformat()
        if norm == "hoje":
            return date.today().isoformat()
        try:
            return date.fromisoformat(valor[:10]).isoformat()
        except ValueError:
            dia = agenda_service.interpretar_data(valor) if hasattr(agenda_service, "interpretar_data") else None
            return dia.isoformat() if dia else ""

    def _sincronizar_lead(self, telefone, dados, criar=False):
        fluxo = dados.get("servico")
        if not fluxo:
            return dados
        detalhes = {k: dados.get(k) for k in ("presenca", "objetivo", "tipo_atendimento", "dor", "destino", "faixa_investimento", "dia", "periodo", "assunto") if dados.get(k)}
        try:
            if criar and not dados.get("lead_id"):
                dados["lead_id"] = self.banco.criar_lead(telefone, servico_interesse=fluxo, nome=dados.get("nome"), ramo=dados.get("ramo"), cidade=dados.get("cidade"), detalhes=detalhes)
            elif dados.get("lead_id"):
                kw = {"detalhes": detalhes}
                for campo in ("nome", "ramo", "cidade", "presenca", "objetivo", "tipo_atendimento", "dor", "destino", "faixa_investimento"):
                    if dados.get(campo):
                        kw[campo] = dados[campo]
                self.banco.atualizar_lead(dados["lead_id"], **kw)
        except Exception as exc:
            logger.warning("salvar lead falhou (%s)", type(exc).__name__)
        return dados

    def _interpretar_livre(self, texto, dados):
        """Local primeiro; IA só quando o texto livre não é claro. Falha da IA não trava."""
        extra = extrair_local(texto)
        if extra.get("interesse"):
            return extra
        try:
            resposta = self.ia.interpretar_mensagem(texto, contexto={k: dados.get(k) for k in ("servico", "ramo", "cidade", "nome") if dados.get(k)})
        except Exception as exc:
            logger.warning("IA falhou (%s), usando menu fixo", type(exc).__name__)
            return extra
        if isinstance(resposta, dict):
            for chave, valor in resposta.items():
                if valor and not extra.get(chave):
                    extra[chave] = valor
            if resposta.get("intencao") in ROTULOS and not extra.get("interesse"):
                extra["interesse"] = resposta["intencao"]
        return extra

    def _avisar_bruno(self, telefone, dados, codigo, tipo_aviso, proximo):
        rotulo = ROTULOS.get(dados.get("servico"), "Interesse")
        linhas = [f"BrunoDev · {tipo_aviso}", "", f"Código: {codigo}", f"Interesse: {rotulo}",
                  f"Nome: {dados.get('nome') or 'não informado'}", f"Telefone: {telefone}"]
        campos = [("ramo", "Ramo"), ("cidade", "Cidade"), ("presenca", "Presença atual"), ("objetivo", "Objetivo"),
                  ("tipo_atendimento", "Tipo de atendimento"), ("dor", "Dor principal"), ("destino", "Destino do anúncio"),
                  ("faixa_investimento", "Faixa de investimento"), ("dia", "Dia"), ("periodo", "Período"), ("assunto", "Assunto")]
        for chave, nome_campo in campos:
            if dados.get(chave):
                valor = dados[chave]
                if chave == "dia":
                    valor = _formatar_dia(valor)
                if chave == "periodo":
                    valor = PERIODO_ROTULO.get(valor, valor)
                linhas.append(f"{nome_campo}: {valor}")
        linhas += [f"Status: registrado", f"Próximo passo: {proximo}"]
        if dados.get("servico") == "falar_com_bruno" and dados.get("agendamento_id"):
            linhas += ["", f"Para confirmar o horário exato ao cliente, responda: CONFIRMAR {dados['agendamento_id']} HH:MM", "Exemplo: CONFIRMAR " + str(dados["agendamento_id"]) + " 19:30"]
        texto = "\n".join(linhas)
        ok = False
        try:
            if hasattr(self.whats, "avisar_bruno"):
                ok = bool(self.whats.avisar_bruno(texto))
            else:
                ok = bool(self.whats.enviar_mensagem(getattr(self.cfg, "telefone_bruno", ""), texto))
        except Exception as exc:
            logger.warning("aviso ao Bruno falhou (%s)", type(exc).__name__)
        logger.info("aviso ao Bruno tipo=%s codigo=%s sucesso=%s", tipo_aviso, codigo, ok)
        return ok

    def _fechar(self, telefone, dados):
        fluxo = dados.get("servico")
        dados = self._sincronizar_lead(telefone, dados)
        ramo, cidade = dados.get("ramo", ""), dados.get("cidade", "")
        nome = dados.get("nome", "")
        if fluxo == "site_profissional":
            texto = (f"✅ Pedido de orçamento de site registrado\n\n"
                     f"Obrigado{', ' + nome if nome else ''}. Registrei o pedido de orçamento de site para o ramo {ramo}, na cidade {cidade}.\n"
                     "O Bruno já recebeu as suas informações e vai entrar em contato para passar o orçamento depois de entender o seu negócio.\n\n"
                     "Obrigado pela confiança na BrunoDev.")
            tipo, proximo = "Pedido de site 🌐", "Bruno montar o orçamento e chamar o cliente"
            codigo = dados.get("lead_id")
        elif fluxo == "atendente_whatsapp":
            texto = (f"✅ Interesse no Atendente + IA registrado\n\n"
                     f"Obrigado{', ' + nome if nome else ''}. Registrei o seu interesse no Atendente + IA para o ramo {ramo}, na cidade {cidade}.\n"
                     "O Bruno vai te mostrar como ele ficaria funcionando no seu negócio.\n\n"
                     "Obrigado pela confiança na BrunoDev.")
            tipo, proximo = "Interesse em Atendente + IA 💬", "Bruno mostrar como ficaria no negócio do cliente"
            codigo = dados.get("lead_id")
        elif fluxo == "meta_ads":
            texto = (f"✅ Interesse em Meta Ads registrado\n\n"
                     f"Obrigado{', ' + nome if nome else ''}. Registrei o seu interesse em Meta Ads para o ramo {ramo}, na cidade {cidade}, com o pacote completo da BrunoDev.\n"
                     "O Bruno vai te passar os próximos passos. Cada campanha depende do negócio, por isso não prometo resultado antes de analisar o seu caso.\n\n"
                     "Obrigado pela confiança na BrunoDev.")
            tipo, proximo = "Interesse em Meta Ads 📣", "Bruno passar os próximos passos do pacote"
            codigo = dados.get("lead_id")
        elif fluxo == "falar_com_bruno":
            try:
                ag_id = self.banco.criar_agendamento_conversa(telefone, nome or None, dados.get("dia"), dados.get("periodo"), dados.get("assunto"))
            except Exception as exc:
                logger.warning("criar agendamento falhou (%s)", type(exc).__name__)
                ag_id = None
            dados["agendamento_id"] = ag_id
            codigo = ag_id
            texto = (f"✅ Conversa registrada\n\n"
                     f"Obrigado{', ' + nome if nome else ''}. Sua conversa com o Bruno foi registrada para {_formatar_dia(dados.get('dia'))}, no período da {PERIODO_ROTULO.get(dados.get('periodo'), dados.get('periodo') or '')}, sobre {dados.get('assunto') or 'o assunto escolhido'}.\n"
                     "O Bruno vai confirmar o horário exato por aqui. Ainda não prometo um horário fechado antes dessa confirmação.\n\n"
                     "Obrigado pela confiança na BrunoDev.")
            tipo, proximo = "Conversa agendada 👤", "Bruno confirmar o horário exato com CONFIRMAR CODIGO HH:MM"
        else:
            texto, tipo, proximo, codigo = APRESENTACAO, "Interesse", "Bruno avaliar", dados.get("lead_id")
        dados["finalizado"] = True
        aviso_ok = self._avisar_bruno(telefone, dados, codigo, tipo, proximo)
        dados["aviso_bruno"] = bool(aviso_ok)
        self._salvar(telefone, "concluido", dados)
        return com_rodape(texto)

    def _responder_passo(self, telefone, etapa, dados, texto, norm):
        fluxo, passo = self._passo_atual(etapa, dados)
        if not passo:
            self._salvar(telefone, "inicio", dados)
            return APRESENTACAO
        # preço no meio do fluxo: não inventa e continua de onde parou
        if any(t in norm for t in PRECO_TERMOS) and fluxo != "falar_com_bruno":
            dados["servico"] = fluxo
            if not dados.get("ramo") and fluxo != "meta_ads":
                self._salvar(telefone, f"{fluxo}:ramo", dados)
                return com_rodape("💰 Sobre valores\n\nNão passo preço por aqui, porque cada projeto é diferente. O Bruno passa o orçamento depois de entender o seu negócio.\n\n💼 Qual é o ramo do seu negócio?")
            if not dados.get("cidade"):
                self._salvar(telefone, f"{fluxo}:cidade", dados)
                return com_rodape("💰 Sobre valores\n\nNão passo preço por aqui, porque cada projeto é diferente. O Bruno passa o orçamento depois de entender o seu negócio.\n\n📍 Qual é a sua cidade?")
            return com_rodape("💰 Sobre valores\n\nNão passo preço por aqui, porque cada projeto é diferente. O Bruno passa o orçamento depois de entender o seu negócio.\n\n" + _pergunta(passo, dados))
        if passo["tipo"] == "escolha":
            opcoes, valores = passo["opcoes"], passo.get("valores", passo["opcoes"])
            escolhido = None
            if texto.isdigit() and 1 <= int(texto) <= len(valores):
                escolhido = valores[int(texto) - 1]
            else:
                for op, val in zip(opcoes, valores):
                    if norm == _norm(val) or norm == _norm(op):
                        escolhido = val
                        break
            if escolhido is None:
                return com_rodape("Desculpe, não entendi essa resposta.\n\n" + _pergunta(passo, dados))
            dados[passo["chave"]] = escolhido
        elif passo["tipo"] == "dias":
            dias = dados.get("dias_oferecidos") or [d.isoformat() for d in dias_uteis()]
            escolhido = None
            if texto.isdigit() and 1 <= int(texto) <= len(dias):
                escolhido = dias[int(texto) - 1]
            else:
                resolvido = self._resolver_dia(texto)
                if resolvido:
                    escolhido = resolvido
            if not escolhido:
                return com_rodape("Desculpe, não entendi essa resposta.\n\n" + _pergunta(passo, dados))
            dados["dia"] = escolhido
        else:
            if len(texto) < 2:
                return com_rodape("Desculpe, não entendi essa resposta.\n\n" + _pergunta(passo, dados))
            valor = texto[:120]
            if passo["chave"] == "nome":
                valor = valor.split("\n")[0][:80]
            dados[passo["chave"]] = valor
        dados["servico"] = fluxo
        dados = self._sincronizar_lead(telefone, dados)
        logger.info("fluxo=%s passo=%s tel ****%s", fluxo, passo["chave"], _digitos(telefone)[-4:])
        return self._proxima_pergunta(telefone, dados)

    # ---------- entrada ----------
    def _processar(self, telefone, texto):
        norm = _norm(texto)
        comando = self._comando_bruno(telefone, texto, norm)
        if comando is not None:
            return comando
        etapa, dados = self._carregar(telefone)
        dados = dict(dados or {})

        if etapa == "sessao_encerrada":
            dados["etapa_anterior"] = dados.get("etapa_anterior") or "inicio"
            self._salvar(telefone, "aguardando_retomada", dados)
            return com_rodape("Que bom te ver de novo. Você tem uma conversa anterior salva comigo.\n\nDigite continuar para seguir de onde parou, sem repetir o que já respondeu, ou menu para começar pelo menu inicial.")
        if etapa == "aguardando_retomada":
            if norm in ("continuar", "continuo", "sim", "quero continuar"):
                anterior = dados.get("etapa_anterior") or "inicio"
                fluxo, passo = self._passo_atual(anterior, dados)
                if passo and not dados.get(passo["chave"]):
                    self._salvar(telefone, anterior, dados)
                    return com_rodape(_pergunta(passo, dados))
                if dados.get("servico") in FLOWS:
                    return self._proxima_pergunta(telefone, dados)
                self._salvar(telefone, "inicio", dados)
                return APRESENTACAO
            if norm in MENU_PALAVRAS:
                self._salvar(telefone, "inicio", dados)
                return APRESENTACAO
            return com_rodape("Digite continuar para seguir de onde parou, ou menu para começar pelo menu inicial.")

        if norm in MENU_PALAVRAS:
            # voltar ao menu preserva tudo que já foi informado no lead
            self._salvar(telefone, "inicio", dados)
            return APRESENTACAO

        fluxo_atual, passo_atual = self._passo_atual(etapa, dados)
        if passo_atual:
            # mudança de assunto no meio do fluxo, preservando o que já foi dito
            extra = extrair_local(texto)
            interesse = extra.get("interesse")
            if not interesse and len(texto) > 12 and not texto.isdigit():
                livre = self._interpretar_livre(texto, dados)
                interesse = livre.get("interesse")
                if interesse and interesse != fluxo_atual:
                    extra = livre
            if interesse and interesse != fluxo_atual:
                dados = self._mesclar(dados, extra, interesse)
                dados.pop("lead_id", None)
                return self._iniciar_fluxo(telefone, interesse, dados, extra)
            return self._responder_passo(telefone, etapa, dados, texto, norm)

        # sem fluxo ativo: apresentação, opção do menu, preço ou texto livre
        if norm in SAUDACOES and not dados.get("servico"):
            self._salvar(telefone, "inicio", {**dados, "ja_iniciou": True})
            return APRESENTACAO
        if texto in MENU_MAP:
            return self._iniciar_fluxo(telefone, MENU_MAP[texto], dados)
        extra = self._interpretar_livre(texto, dados)
        interesse = extra.get("interesse")
        eh_preco = any(t in norm for t in PRECO_TERMOS)
        if eh_preco and not interesse:
            interesse = "site_profissional"
        if interesse:
            dados = self._mesclar(dados, extra, interesse)
            resposta = self._iniciar_fluxo(telefone, interesse, dados)
            if eh_preco:
                return com_rodape("💰 Sobre valores\n\nNão passo preço por aqui, porque cada projeto é diferente. O Bruno passa o orçamento depois de entender o seu negócio.\n\n" + resposta.replace(RODAPE, "").rstrip())
            return resposta
        self._salvar(telefone, "inicio", {**dados, "ja_iniciou": True})
        return APRESENTACAO

    # ---------- inatividade ----------
    def verificar_inatividade(self, agora=None):
        agora = agora or datetime.now()
        try:
            candidatas = self.banco.conversas_para_inatividade()
        except Exception as exc:
            logger.warning("inatividade consulta falhou (%s)", type(exc).__name__)
            return 0
        limite = int(getattr(self.cfg, "inatividade_segundos", 60))
        enviados = 0
        for telefone, etapa, dados in candidatas:
            dados = dict(dados or {})
            if etapa in ETAPAS_FINAIS or dados.get("inatividade_enviada"):
                continue
            ultima = dados.get("ultima_atividade")
            if ultima:
                try:
                    ultima_dt = datetime.fromisoformat(str(ultima))
                except ValueError:
                    ultima_dt = None
                if ultima_dt and (agora - ultima_dt).total_seconds() < limite:
                    continue
            try:
                if not self.banco.marcar_encerramento_inatividade(telefone, etapa):
                    continue
            except Exception:
                continue
            dados["etapa_anterior"] = etapa
            dados["inatividade_enviada"] = True
            self._salvar(telefone, "sessao_encerrada", dados)
            mensagem = ("Como não tive retorno, vou encerrar esta conversa por enquanto e voltar ao menu inicial. "
                        "Suas informações ficaram salvas. Quando quiser continuar, é só chamar aqui.")
            ok = False
            try:
                ok = bool(self.whats.enviar_mensagem(telefone, mensagem))
            except Exception as exc:
                logger.warning("encerramento por inatividade falhou (%s)", type(exc).__name__)
            if ok:
                self._historico(telefone, "enviada", mensagem)
            logger.info("inatividade tel ****%s etapa=%s enviado=%s", _digitos(telefone)[-4:], etapa, ok)
            enviados += 1
        return enviados


conversa = ConversationService()
Conversation = ConversationService


def processar_mensagem(telefone, texto):
    return conversa.processar(telefone, texto)


