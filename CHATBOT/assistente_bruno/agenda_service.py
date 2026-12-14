"""Agenda real: gera vagas, valida dia e confere ocupação. A IA não entra aqui."""
import unicodedata
from datetime import date, datetime, time, timedelta

import config
import database
from logger import logger

DIAS_SEMANA = ["segunda", "terça", "quarta", "quinta", "sexta", "sábado", "domingo"]


class AgendaService:
    """Regras de agenda. Classe facilita testar com banco fake."""

    def __init__(self, cfg=None, banco=None):
        self.cfg = cfg or config.cfg
        self.banco = banco or database.banco

    @staticmethod
    def normalizar(texto: str) -> str:
        texto = unicodedata.normalize("NFD", (texto or "").lower())
        return "".join(c for c in texto if unicodedata.category(c) != "Mn").strip()

    def tipo_por_texto(self, texto: str):
        alvo = self.normalizar(texto)
        for tipo in self.cfg.tipos_compromisso:
            if alvo in (self.normalizar(tipo["nome"]), self.normalizar(tipo["id"])):
                return tipo
            if alvo and alvo in self.normalizar(tipo["nome"]):
                return tipo
        return None

    def interpretar_data(self, texto: str):
        alvo = self.normalizar(texto)
        hoje = date.today()
        if alvo in ("hoje",):
            return hoje
        if alvo in ("amanha",):
            return hoje + timedelta(days=1)
        nomes = {"segunda": 0, "terca": 1, "quarta": 2, "quinta": 3, "sexta": 4, "sabado": 5, "domingo": 6}
        for nome, dia_semana in nomes.items():
            if nome in alvo:
                delta = (dia_semana - hoje.weekday()) % 7
                if delta == 0 and "proxima" not in alvo and "proximo" not in alvo:
                    return hoje
                if delta == 0:
                    delta = 7
                return hoje + timedelta(days=delta)
        for formato in ("%d/%m/%Y", "%d/%m"):
            try:
                parsed = datetime.strptime(alvo, formato).date()
                if formato == "%d/%m":
                    parsed = parsed.replace(year=hoje.year)
                    if parsed < hoje:
                        parsed = parsed.replace(year=hoje.year + 1)
                return parsed
            except ValueError:
                continue
        try:
            return date.fromisoformat(alvo)
        except ValueError:
            return None

    def dia_aberto(self, dia: date) -> bool:
        if dia.weekday() == 6:
            return False
        return dia.weekday() in self.cfg.dias_abertos

    @staticmethod
    def _parse_hora(valor: str):
        try:
            return datetime.strptime(valor, "%H:%M").time()
        except (ValueError, TypeError):
            return None

    def gerar_horarios_do_dia(self, dia: date):
        if not self.dia_aberto(dia):
            return []
        abertura = self._parse_hora(self.cfg.hora_abertura)
        fechamento = self._parse_hora(self.cfg.hora_fechamento)
        if abertura is None or fechamento is None:
            return []
        almoco_ini = self._parse_hora(self.cfg.hora_almoco_inicio)
        almoco_fim = self._parse_hora(self.cfg.hora_almoco_fim)
        passo = timedelta(minutes=self.cfg.intervalo_min)
        atual = datetime.combine(dia, abertura)
        fim = datetime.combine(dia, fechamento)
        vagas = []
        while atual + passo <= fim:
            hora = atual.time()
            if not (almoco_ini and almoco_fim and almoco_ini <= hora < almoco_fim):
                vagas.append(atual.strftime("%H:%M"))
            atual += passo
        return vagas

    def horarios_livres(self, dia: date, periodo: str = ""):
        if not self.dia_aberto(dia):
            logger.info("dia fechado %s", dia.isoformat())
            return []
        ocupados = self.banco.horarios_ocupados(dia.isoformat())
        agora = datetime.now()
        livres = []
        for horario in self.gerar_horarios_do_dia(dia):
            if horario in ocupados:
                continue
            if dia == date.today() and datetime.combine(dia, time.fromisoformat(horario)) <= agora:
                continue
            if periodo == "manha" and horario >= "12:00":
                continue
            if periodo == "tarde" and horario < "12:00":
                continue
            if periodo == "noite" and horario < "18:00":
                continue
            livres.append(horario)
        return livres

    def data_valida_para_marcacao(self, dia: date) -> str:
        hoje = date.today()
        if dia < hoje:
            return "Essa data já passou."
        if dia > hoje + timedelta(days=self.cfg.dias_a_frente):
            return f"Só é possível agendar até {self.cfg.dias_a_frente} dias à frente."
        if dia.weekday() == 6:
            return "Aos domingos não há atendimento."
        if not self.dia_aberto(dia):
            return "Nesse dia não há atendimento."
        return ""

    @staticmethod
    def formatar_data(dia: date) -> str:
        return f"{DIAS_SEMANA[dia.weekday()]}, {dia.strftime('%d/%m/%Y')}"


agenda = AgendaService()
Agenda = AgendaService

# --- Funções legadas ---
def normalizar(texto: str): return AgendaService.normalizar(texto)
def tipo_por_texto(texto: str): return agenda.tipo_por_texto(texto)
def interpretar_data(texto: str): return agenda.interpretar_data(texto)
def dia_aberto(dia: date): return agenda.dia_aberto(dia)
def gerar_horarios_do_dia(dia: date): return agenda.gerar_horarios_do_dia(dia)
def horarios_livres(dia: date, periodo: str = ""): return agenda.horarios_livres(dia, periodo)
def data_valida_para_marcacao(dia: date): return agenda.data_valida_para_marcacao(dia)
def formatar_data(dia: date): return AgendaService.formatar_data(dia)
