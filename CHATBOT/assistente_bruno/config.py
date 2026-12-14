"""BrunoDev Atendente - configuracao (sera copiado para config.py)."""
import os
from dataclasses import dataclass, field
from dotenv import load_dotenv
load_dotenv()

@dataclass
class Configuracao:
    assistente_nome: str = "Atendente BrunoDev"
    empresa_nome: str = "BrunoDev"
    nome_bruno: str = "Bruno"
    assinatura: str = "BrunoDev"
    frase_boas_vindas: str = "Atendimento BrunoDev: sites, WhatsApp inteligente e Meta Ads para sua empresa vender mais."
    telefone_bruno: str = field(default_factory=lambda: os.getenv("TELEFONE_BRUNO", "PARA PREENCHER"))
    hora_abertura: str = "09:00"
    hora_fechamento: str = "18:00"
    hora_almoco_inicio: str = ""
    hora_almoco_fim: str = ""
    intervalo_min: int = 60
    dias_abertos: list = field(default_factory=lambda: [0, 1, 2, 3, 4, 5])
    dias_a_frente: int = 14
    inatividade_segundos: int = field(default_factory=lambda: int(os.getenv("INATIVIDADE_SEGUNDOS", os.getenv("SESSION_TIMEOUT_SECONDS", "60"))))
    resumo_dias: int = field(default_factory=lambda: int(os.getenv("RESUMO_DIAS", "7")))
    openai_model: str = "gpt-4o-mini"
    openai_api_key: str = field(default_factory=lambda: os.getenv("OPENAI_API_KEY", ""))
    whatsapp_api_token: str = field(default_factory=lambda: os.getenv("WHATSAPP_API_TOKEN", ""))
    whatsapp_phone_number_id: str = field(default_factory=lambda: os.getenv("WHATSAPP_PHONE_NUMBER_ID", ""))
    whatsapp_verify_token: str = field(default_factory=lambda: os.getenv("WHATSAPP_VERIFY_TOKEN", ""))
    whatsapp_business_account_id: str = field(default_factory=lambda: os.getenv("WHATSAPP_BUSINESS_ACCOUNT_ID", ""))
    # MySQL Azure - so via .env, nunca no codigo
    mysql_host: str = field(default_factory=lambda: os.getenv("MYSQL_HOST", ""))
    mysql_port: int = field(default_factory=lambda: int(os.getenv("MYSQL_PORT", "3306")))
    mysql_user: str = field(default_factory=lambda: os.getenv("MYSQL_USER", ""))
    mysql_password: str = field(default_factory=lambda: os.getenv("MYSQL_PASSWORD", ""))
    mysql_database: str = field(default_factory=lambda: os.getenv("MYSQL_DATABASE", "brunodev_atendente"))
    mysql_ssl_ca: str = field(default_factory=lambda: os.getenv("MYSQL_SSL_CA", ""))
    servicos: list = field(default_factory=lambda: [
        {"id": "site_profissional", "codigo": "site_profissional", "nome": "Site profissional", "duracao_min": 60, "descricao": "Site profissional para a sua empresa apresentar serviços e receber contatos."},
        {"id": "atendente_whatsapp", "codigo": "atendente_whatsapp", "nome": "Atendente Inteligente no WhatsApp", "duracao_min": 60, "descricao": "Atendente inteligente no WhatsApp para responder clientes, captar leads e agendar conversas."},
        {"id": "meta_ads", "codigo": "meta_ads", "nome": "Campanhas no Meta Ads", "duracao_min": 60, "descricao": "Campanhas no Meta Ads para atrair clientes no Facebook e no Instagram."},
        {"id": "conversa_bruno", "codigo": "conversa_bruno", "nome": "Conversa com o Bruno", "duracao_min": 30, "descricao": "Conversa com o Bruno para entender seu projeto."},
    ])
    tipos_compromisso: list = field(default_factory=lambda: [
        {"id": "conversa_bruno", "nome": "Conversa com o Bruno", "duracao_min": 30},
        {"id": "site_profissional", "nome": "Site profissional", "duracao_min": 60},
        {"id": "atendente_whatsapp", "nome": "Atendente no WhatsApp", "duracao_min": 60},
        {"id": "meta_ads", "nome": "Meta Ads", "duracao_min": 60},
    ])
    menu_opcoes: str = (
        "BrunoDev ✨\n"
        "Atendimento inteligente para o seu negócio\n\n"
        "Como posso te ajudar hoje?\n\n"
        "➡️ 1. 🌐 Site profissional\n"
        "➡️ 2. 💬 Atendente no WhatsApp\n"
        "➡️ 3. 📣 Anunciar no Meta Ads\n"
        "➡️ 4. 👤 Falar com o Bruno\n\n"
        "👉 Responda com o número da opção."
    )

cfg = Configuracao()
config = cfg
OPENAI_API_KEY = cfg.openai_api_key
WHATSAPP_API_TOKEN = cfg.whatsapp_api_token
WHATSAPP_PHONE_NUMBER_ID = cfg.whatsapp_phone_number_id
WHATSAPP_VERIFY_TOKEN = cfg.whatsapp_verify_token
WHATSAPP_BUSINESS_ACCOUNT_ID = cfg.whatsapp_business_account_id
ASSISTENTE_NOME = cfg.assistente_nome
EMPRESA_NOME = cfg.empresa_nome
NOME_BRUNO = cfg.nome_bruno
ASSINATURA = cfg.assinatura
TELEFONE_BRUNO = cfg.telefone_bruno
TIPOS_COMPROMISSO = cfg.tipos_compromisso
SERVICOS = cfg.servicos
HORA_ABERTURA = cfg.hora_abertura
HORA_FECHAMENTO = cfg.hora_fechamento
HORA_ALMOCO_INICIO = cfg.hora_almoco_inicio
HORA_ALMOCO_FIM = cfg.hora_almoco_fim
INTERVALO_ENTRE_COMPROMISSOS_MIN = cfg.intervalo_min
DIAS_ABERTOS = cfg.dias_abertos
DIAS_A_FRENTE = cfg.dias_a_frente
DATABASE_PATH = ""
OPENAI_MODEL = cfg.openai_model
INATIVIDADE_SEGUNDOS = cfg.inatividade_segundos
RESUMO_DIAS = cfg.resumo_dias
MENU_OPCOES = cfg.menu_opcoes
MYSQL_HOST = cfg.mysql_host
MYSQL_PORT = cfg.mysql_port
MYSQL_USER = cfg.mysql_user
MYSQL_PASSWORD = cfg.mysql_password
MYSQL_DATABASE = cfg.mysql_database
AppConfig = Configuracao
