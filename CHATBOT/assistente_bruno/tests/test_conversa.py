"""19 testes da conversa por camadas, com banco, WhatsApp e IA falsos."""
from datetime import datetime, timedelta
from types import SimpleNamespace

import pytest

from conversation_service import ConversationService

BRUNO = "5511999999999"
CLIENTE = "5585111111111"
OUTRO = "5585222222222"


class FakeBanco:
    def __init__(self):
        self.conversas = {}
        self.leads = []
        self.agendamentos = []
        self.historicos = []
        self.processadas = set()
        self._lead = 0
        self._ag = 0

    def carregar_conversa(self, tel):
        etapa, dados = self.conversas.get(tel, ("inicio", {}))
        return etapa, dict(dados)

    def salvar_conversa(self, tel, etapa, dados):
        self.conversas[tel] = (etapa, dict(dados))

    def criar_lead(self, tel, servico_interesse=None, nome=None, ramo=None, cidade=None, detalhes=None):
        self._lead += 1
        self.leads.append({"id": self._lead, "telefone": tel, "servico_interesse": servico_interesse,
                           "nome": nome, "ramo": ramo, "cidade": cidade, "status": "novo", "detalhes": detalhes or {}})
        return self._lead

    def atualizar_lead(self, lead_id, **kw):
        for lead in self.leads:
            if lead["id"] == lead_id:
                lead.update({k: v for k, v in kw.items() if v})
        return True

    def lead_por_telefone(self, tel):
        return self.leads[-1] if self.leads else None

    def leads_recentes(self, limite=10):
        return list(reversed(self.leads))[:limite]

    def criar_agendamento_conversa(self, tel, nome, data, periodo, assunto):
        self._ag += 1
        self.agendamentos.append({"id": self._ag, "telefone": tel, "nome": nome, "data": data,
                                  "periodo": periodo, "assunto": assunto, "horario_exato": None, "status": "pendente"})
        return self._ag

    def buscar_agendamento_conversa(self, codigo):
        return next((a for a in self.agendamentos if a["id"] == codigo), None)

    def confirmar_agendamento_conversa(self, codigo, horario):
        ag = self.buscar_agendamento_conversa(codigo)
        if not ag or ag["status"] != "pendente":
            return False
        ag["horario_exato"], ag["status"] = horario, "confirmado"
        return True

    def agendamentos_conversa(self, limite=20):
        return [a for a in self.agendamentos if a["status"] in ("pendente", "confirmado")][:limite]

    def resumo_contagem(self, dias=7):
        por = {}
        for lead in self.leads:
            por[lead["servico_interesse"]] = por.get(lead["servico_interesse"], 0) + 1
        return {"novos": len(self.leads), "site_profissional": por.get("site_profissional", 0),
                "atendente_whatsapp": por.get("atendente_whatsapp", 0), "meta_ads": por.get("meta_ads", 0),
                "agendamentos": len(self.agendamentos_conversa())}

    def registrar_historico(self, tel, direcao, texto):
        self.historicos.append({"telefone": tel, "direcao": direcao, "texto": texto})

    def historico(self, tel, limite=10):
        return [h for h in self.historicos if h["telefone"] == tel][-limite:]

    def conversas_para_inatividade(self):
        return [(tel, etapa, dict(dados)) for tel, (etapa, dados) in self.conversas.items()]

    def marcar_encerramento_inatividade(self, tel, etapa):
        atual, dados = self.conversas.get(tel, (None, {}))
        if atual != etapa or dados.get("inatividade_enviada"):
            return False
        dados = dict(dados)
        dados["inatividade_enviada"] = True
        self.conversas[tel] = ("sessao_encerrada", dados)
        return True

    def tentar_marcar_processada(self, mid, tel=""):
        if mid in self.processadas:
            return False
        self.processadas.add(mid)
        return True


class FakeWhats:
    def __init__(self):
        self.enviadas = []
        self.avisos = []

    def enviar_mensagem(self, tel, texto):
        self.enviadas.append((tel, texto))
        return True

    def avisar_bruno(self, texto):
        self.avisos.append(texto)
        return True


class FakeIA:
    def interpretar_mensagem(self, texto, contexto=None):
        return {"intencao": "desconhecido", "interesse": ""}


class IAQuebrada:
    def interpretar_mensagem(self, texto, contexto=None):
        raise RuntimeError("sem credito")


@pytest.fixture()
def ctx():
    banco, whats = FakeBanco(), FakeWhats()
    cfg = SimpleNamespace(telefone_bruno=BRUNO, inatividade_segundos=60, resumo_dias=7)
    svc = ConversationService(cfg=cfg, ia=FakeIA(), banco=banco, whats=whats)
    return svc, banco, whats


def fechar_site(svc, tel=CLIENTE):
    svc.processar(tel, "oi")
    svc.processar(tel, "1")
    svc.processar(tel, "barbearia")
    svc.processar(tel, "Fortaleza")
    svc.processar(tel, "1")
    svc.processar(tel, "1")
    return svc.processar(tel, "Carlos")


def fechar_agendamento(svc, tel=CLIENTE):
    svc.processar(tel, "oi")
    svc.processar(tel, "4")
    svc.processar(tel, "1")
    svc.processar(tel, "3")
    svc.processar(tel, "1")
    return svc.processar(tel, "Carlos")


def test_01_oi_mostra_apresentacao(ctx):
    svc, _, _ = ctx
    r = svc.processar(CLIENTE, "oi")
    assert "Olá, seja bem-vindo à BrunoDev ✨" in r
    for op in ("1. 🌐 Site profissional", "2. 💬 Atendente + IA no WhatsApp", "3. 📣 Anunciar no Meta Ads", "4. 👤 Falar com o Bruno"):
        assert op in r
    assert "*" not in r


def test_02_opcao1_completa_e_salva_lead(ctx):
    svc, banco, whats = ctx
    r = fechar_site(svc)
    assert "Pedido de orçamento de site registrado" in r and "barbearia" in r and "Fortaleza" in r
    lead = banco.leads[-1]
    assert lead["servico_interesse"] == "site_profissional" and lead["ramo"] == "barbearia"
    assert lead["cidade"] == "Fortaleza" and lead["nome"] == "Carlos" and lead["telefone"] == CLIENTE
    assert whats.avisos and "Pedido de site" in whats.avisos[-1]


def test_03_opcao2_barbearia_completa(ctx):
    svc, banco, _ = ctx
    svc.processar(CLIENTE, "oi")
    r = svc.processar(CLIENTE, "2")
    assert "já está falando com um atendente" in r
    svc.processar(CLIENTE, "barbearia")
    svc.processar(CLIENTE, "Fortaleza")
    svc.processar(CLIENTE, "1")
    svc.processar(CLIENTE, "2")
    r = svc.processar(CLIENTE, "Carlos")
    assert "Atendente + IA" in r
    lead = banco.leads[-1]
    assert lead["servico_interesse"] == "atendente_whatsapp" and lead["ramo"] == "barbearia"


def test_04_preco_nao_inventa_e_pede_ramo_cidade(ctx):
    svc, _, _ = ctx
    r = svc.processar(CLIENTE, "quanto custa um site?")
    assert "Bruno passa o orçamento" in r and "ramo" in r.lower()
    assert "R$" not in r


def test_05_opcao3_completa_ate_200(ctx):
    svc, banco, _ = ctx
    svc.processar(CLIENTE, "oi")
    svc.processar(CLIENTE, "3")
    svc.processar(CLIENTE, "1")
    svc.processar(CLIENTE, "loja")
    svc.processar(CLIENTE, "Fortaleza")
    r = svc.processar(CLIENTE, "2")
    assert "Até R$ 50" in r and "De R$ 100 a R$ 200" in r and "R$ 500" not in r
    svc.processar(CLIENTE, "3")
    r = svc.processar(CLIENTE, "Carlos")
    assert "Meta Ads" in r and "não prometo resultado" in r
    assert banco.leads[-1]["servico_interesse"] == "meta_ads"


def test_06_opcao4_agenda_e_avisa_bruno(ctx):
    svc, banco, whats = ctx
    r = fechar_agendamento(svc)
    assert "Conversa registrada" in r and "confirmar o horário exato" in r
    assert len(banco.agendamentos) == 1
    ag = banco.agendamentos[0]
    assert ag["periodo"] == "noite" and ag["assunto"] == "Site profissional" and ag["nome"] == "Carlos"
    assert whats.avisos and f"CONFIRMAR {ag['id']} HH:MM" in whats.avisos[-1]
    dias = svc.processar(OUTRO, "4")
    assert dias.count("➡️") <= 4


def test_07_menu_no_meio_preserva_dados(ctx):
    svc, banco, _ = ctx
    svc.processar(CLIENTE, "oi")
    svc.processar(CLIENTE, "1")
    svc.processar(CLIENTE, "barbearia")
    r = svc.processar(CLIENTE, "menu")
    assert "Como posso te ajudar hoje?" in r
    assert banco.leads[-1]["ramo"] == "barbearia"


def test_08_resposta_invalida_repete_pergunta_atual(ctx):
    svc, _, _ = ctx
    svc.processar(CLIENTE, "oi")
    svc.processar(CLIENTE, "1")
    svc.processar(CLIENTE, "barbearia")
    svc.processar(CLIENTE, "Fortaleza")
    r = svc.processar(CLIENTE, "9")
    assert "não entendi" in r and "Tenho Instagram" in r
    assert "Como posso te ajudar hoje?" not in r


def test_09_mensagem_repetida_nao_duplica():
    import main
    banco, whats = FakeBanco(), FakeWhats()
    chamadas = []
    main.banco, main.whats = banco, whats
    main.conversa = SimpleNamespace(processar=lambda tel, txt: chamadas.append(txt) or "resposta")
    msg = {"type": "text", "id": "wamid.1", "from": CLIENTE, "text": {"body": "oi"}}
    main._processar(msg)
    main._processar(msg)
    assert chamadas == ["oi"] and len(whats.enviadas) == 1


def test_10_falha_openai_usa_menu_fixo(ctx):
    svc, banco, whats = ctx
    svc.ia = IAQuebrada()
    r = svc.processar(CLIENTE, "oi")
    assert "Como posso te ajudar hoje?" in r
    r = svc.processar(CLIENTE, "1")
    assert "ramo" in r.lower()
    r = svc.processar(CLIENTE, "texto qualquer sem sentido")
    assert r  # continua respondendo


def test_11_confirmar_pelo_bruno(ctx):
    svc, banco, whats = ctx
    fechar_agendamento(svc)
    ag = banco.agendamentos[0]
    whats.enviadas.clear()
    r = svc.processar(BRUNO, f"CONFIRMAR {ag['id']} 19:30")
    assert "confirmado" in r and "cliente foi avisado" in r
    assert banco.agendamentos[0]["status"] == "confirmado"
    assert banco.agendamentos[0]["horario_exato"] == "19:30"
    assert whats.enviadas and whats.enviadas[-1][0] == CLIENTE and "19:30" in whats.enviadas[-1][1]


def test_12_confirmar_por_outro_e_recusado(ctx):
    svc, banco, _ = ctx
    fechar_agendamento(svc)
    ag = banco.agendamentos[0]
    svc.processar(OUTRO, f"CONFIRMAR {ag['id']} 19:30")
    assert banco.agendamentos[0]["status"] == "pendente"
    assert banco.agendamentos[0]["horario_exato"] is None


def test_13_texto_livre_site_barbearia_fortaleza(ctx):
    svc, banco, _ = ctx
    r = svc.processar(CLIENTE, "quero um site para minha barbearia em Fortaleza")
    assert "Como posso te ajudar hoje?" not in r
    assert banco.leads[-1]["ramo"] == "barbearia"
    etapa, dados = banco.carregar_conversa(CLIENTE)
    assert dados["cidade"] == "Fortaleza"


def test_14_muda_de_assunto_preserva_dados(ctx):
    svc, banco, _ = ctx
    svc.processar(CLIENTE, "oi")
    svc.processar(CLIENTE, "1")
    svc.processar(CLIENTE, "barbearia")
    r = svc.processar(CLIENTE, "quero anunciar minha loja")
    assert "atrair" in r
    etapa, dados = banco.carregar_conversa(CLIENTE)
    assert dados["servico"] == "meta_ads"


def test_15_falar_com_bruno_amanha_a_noite(ctx):
    svc, _, _ = ctx
    r = svc.processar(CLIENTE, "quero falar com o Bruno amanhã à noite")
    assert "Sobre o que você quer conversar?" in r
    etapa, dados = svc.banco.carregar_conversa(CLIENTE)
    assert dados["periodo"] == "noite" and dados["dia"]


def test_16_comandos_internos_so_bruno(ctx):
    svc, banco, _ = ctx
    fechar_site(svc)
    fechar_agendamento(svc, OUTRO)
    leads = svc.processar(BRUNO, "LEADS")
    assert "Código" in leads and "Site profissional" in leads
    ags = svc.processar(BRUNO, "AGENDAMENTOS")
    assert "Código" in ags
    conv = svc.processar(BRUNO, f"CONVERSA {banco.leads[-1]['id']}")
    assert "Conversa código" in conv
    resumo = svc.processar(BRUNO, "RESUMO")
    assert "Leads novos" in resumo and "Agendamentos" in resumo


def test_17_outro_numero_sem_acesso(ctx):
    svc, banco, _ = ctx
    fechar_site(svc)
    for comando in ("LEADS", "AGENDAMENTOS", "RESUMO", "CONVERSA 1"):
        r = svc.processar(OUTRO, comando)
        assert "Código" not in r and (banco.leads[-1]["nome"] or "") not in r


def _envelhecer(banco, tel, agora):
    etapa, dados = banco.carregar_conversa(tel)
    dados = dict(dados)
    dados["ultima_atividade"] = (agora - timedelta(seconds=61)).isoformat()
    banco.salvar_conversa(tel, etapa, dados)


def test_18_inatividade_encerra_uma_vez_e_preserva(ctx):
    svc, banco, whats = ctx
    svc.processar(CLIENTE, "oi")
    svc.processar(CLIENTE, "1")
    svc.processar(CLIENTE, "barbearia")
    agora = datetime.now()
    _envelhecer(banco, CLIENTE, agora)
    assert svc.verificar_inatividade(agora=agora) == 1
    assert svc.verificar_inatividade(agora=agora) == 0
    encerramentos = [t for _, t in whats.enviadas if "vou encerrar esta conversa" in t]
    assert len(encerramentos) == 1
    r = svc.processar(CLIENTE, "oi")
    assert "conversa anterior salva" in r
    r = svc.processar(CLIENTE, "continuar")
    assert "cidade" in r.lower()
    assert banco.leads[-1]["ramo"] == "barbearia"


def test_19_fluxo_concluido_sem_encerramento(ctx):
    svc, banco, whats = ctx
    fechar_site(svc)
    agora = datetime.now()
    _envelhecer(banco, CLIENTE, agora)
    assert svc.verificar_inatividade(agora=agora) == 0
    assert not [t for _, t in whats.enviadas if "vou encerrar" in t]
