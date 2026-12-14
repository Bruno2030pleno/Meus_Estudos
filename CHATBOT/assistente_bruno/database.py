"""Banco MySQL Azure: clientes, servicos, leads, agendamentos, mensagens, conversas."""
import json
import pymysql
import pymysql.cursors
import config
from logger import logger

SCHEMA = [
"""CREATE TABLE IF NOT EXISTS clientes (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  nome VARCHAR(120) NULL,
  telefone VARCHAR(20) NOT NULL,
  criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  atualizado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id), UNIQUE KEY ux_clientes_telefone (telefone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
"""CREATE TABLE IF NOT EXISTS servicos (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  codigo VARCHAR(50) NOT NULL, nome VARCHAR(120) NOT NULL, descricao TEXT NULL,
  duracao_min INT NOT NULL DEFAULT 60, ativo TINYINT(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (id), UNIQUE KEY ux_servicos_codigo (codigo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
"""CREATE TABLE IF NOT EXISTS leads (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  nome VARCHAR(120) NULL, telefone VARCHAR(20) NOT NULL,
  ramo VARCHAR(120) NULL, cidade VARCHAR(120) NULL,
  servico_interesse VARCHAR(50) NULL,
  status ENUM('novo','contatado','qualificado','proposta','fechado','perdido') NOT NULL DEFAULT 'novo',
  cliente_id BIGINT UNSIGNED NULL,
  criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  atualizado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id), KEY ix_leads_telefone (telefone), KEY ix_leads_status (status),
  CONSTRAINT fk_leads_cliente FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
"""CREATE TABLE IF NOT EXISTS agendamentos (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  cliente_id BIGINT UNSIGNED NOT NULL, servico_id INT UNSIGNED NULL,
  data DATE NOT NULL, horario TIME NOT NULL,
  status ENUM('ativo','cancelado','concluido') NOT NULL DEFAULT 'ativo',
  slot_ativo VARCHAR(32) GENERATED ALWAYS AS (CASE WHEN status='ativo' THEN CONCAT(data,' ',horario) ELSE NULL END) STORED,
  criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id), UNIQUE KEY ux_agenda_slot_ativo (slot_ativo), KEY ix_agenda_cliente (cliente_id),
  CONSTRAINT fk_agenda_cliente FOREIGN KEY (cliente_id) REFERENCES clientes(id),
  CONSTRAINT fk_agenda_servico FOREIGN KEY (servico_id) REFERENCES servicos(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
"""CREATE TABLE IF NOT EXISTS mensagens_processadas (
  message_id VARCHAR(128) NOT NULL, telefone VARCHAR(20) NULL,
  criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP, PRIMARY KEY (message_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
"""CREATE TABLE IF NOT EXISTS conversas (
  telefone VARCHAR(20) NOT NULL, etapa VARCHAR(60) NOT NULL DEFAULT 'inicio', dados JSON NULL,
  atualizado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP, PRIMARY KEY (telefone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
"""CREATE TABLE IF NOT EXISTS agendamentos_conversa (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  telefone VARCHAR(20) NOT NULL, nome VARCHAR(120) NULL,
  data DATE NULL, periodo VARCHAR(20) NULL, assunto VARCHAR(160) NULL,
  horario_exato TIME NULL,
  status ENUM('pendente','confirmado','cancelado') NOT NULL DEFAULT 'pendente',
  criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  atualizado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id), KEY ix_agconv_telefone (telefone), KEY ix_agconv_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
"""CREATE TABLE IF NOT EXISTS historico_mensagens (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  telefone VARCHAR(20) NOT NULL, direcao ENUM('recebida','enviada') NOT NULL, texto TEXT NULL,
  criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id), KEY ix_hist_telefone (telefone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
]
# Migração segura e reversível: só adiciona coluna nova se ela ainda não existir.
# Para voltar atrás: ALTER TABLE leads DROP COLUMN detalhes, DROP COLUMN presenca, ... ;
# ALTER TABLE conversas DROP COLUMN ultima_atividade, DROP COLUMN inatividade_enviada;
# DROP TABLE agendamentos_conversa; DROP TABLE historico_mensagens;
MIGRACOES_COLUNAS = [
 ("leads", "detalhes", "JSON NULL"), ("leads", "presenca", "VARCHAR(160) NULL"),
 ("leads", "objetivo", "VARCHAR(200) NULL"), ("leads", "tipo_atendimento", "VARCHAR(200) NULL"),
 ("leads", "dor", "VARCHAR(200) NULL"), ("leads", "destino", "VARCHAR(160) NULL"),
 ("leads", "faixa_investimento", "VARCHAR(80) NULL"),
 ("conversas", "ultima_atividade", "TIMESTAMP NULL"), ("conversas", "inatividade_enviada", "TINYINT(1) NOT NULL DEFAULT 0"),
]

SEED_SERVICOS = [
 ("site_profissional","Site profissional","Site profissional para sua empresa apresentar servicos e receber contatos.",60),
 ("atendente_whatsapp","Atendente Inteligente no WhatsApp","Atendente inteligente no WhatsApp para responder clientes, captar leads e agendar conversas.",60),
 ("meta_ads","Campanhas no Meta Ads","Campanhas no Meta Ads para atrair clientes no Facebook e Instagram.",60),
 ("conversa_bruno","Conversa com o Bruno","Conversa com o Bruno para entender seu projeto.",30),
]

class BancoDeDados:
    def __init__(self, cfg=None):
        self.cfg = cfg or config.cfg
    def conectar(self):
        kwargs = dict(host=self.cfg.mysql_host, port=self.cfg.mysql_port, user=self.cfg.mysql_user,
                      password=self.cfg.mysql_password, database=self.cfg.mysql_database,
                      charset="utf8mb4", cursorclass=pymysql.cursors.DictCursor, autocommit=False, connect_timeout=15)
        # Azure exige TLS
        kwargs["ssl"] = {"ssl": {}}
        return pymysql.connect(**kwargs)
    def init_db(self):
        with self.conectar() as conn:
            with conn.cursor() as cur:
                for stmt in SCHEMA: cur.execute(stmt)
                for tabela, coluna, definicao in MIGRACOES_COLUNAS:
                    cur.execute("SELECT COUNT(*) AS n FROM INFORMATION_SCHEMA.COLUMNS WHERE TABLE_SCHEMA=DATABASE() AND TABLE_NAME=%s AND COLUMN_NAME=%s", (tabela, coluna))
                    if not cur.fetchone()["n"]:
                        cur.execute(f"ALTER TABLE {tabela} ADD COLUMN {coluna} {definicao}")
                for cod,nome,desc,dur in SEED_SERVICOS:
                    cur.execute("INSERT INTO servicos(codigo,nome,descricao,duracao_min) VALUES (%s,%s,%s,%s) ON DUPLICATE KEY UPDATE nome=VALUES(nome),descricao=VALUES(descricao),duracao_min=VALUES(duracao_min)",(cod,nome,desc,dur))
            conn.commit()
        logger.info("MySQL init_db ok db=%s", self.cfg.mysql_database)
    # mensagens duplicadas Meta
    def ja_processou(self, message_id):
        with self.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT 1 FROM mensagens_processadas WHERE message_id=%s",(message_id,)); return cur.fetchone() is not None
    def tentar_marcar_processada(self, message_id, telefone=""):
        """Retorna True se nova, False se duplicada. Atomico via PK."""
        try:
            with self.conectar() as conn:
                with conn.cursor() as cur: cur.execute("INSERT INTO mensagens_processadas(message_id,telefone) VALUES (%s,%s)",(message_id,telefone))
                conn.commit(); return True
        except pymysql.err.IntegrityError: return False
    def marcar_processada(self, message_id): self.tentar_marcar_processada(message_id)
    # clientes / leads
    def obter_ou_criar_cliente(self, telefone, nome=None):
        tel="".join(c for c in (telefone or "") if c.isdigit())
        with self.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO clientes(telefone,nome) VALUES (%s,%s) ON DUPLICATE KEY UPDATE nome=COALESCE(VALUES(nome),nome)",(tel,nome))
                cur.execute("SELECT * FROM clientes WHERE telefone=%s",(tel,)); row=cur.fetchone()
            conn.commit(); return row
    def criar_lead(self, telefone, servico_interesse=None, nome=None, ramo=None, cidade=None, detalhes=None):
        cli=self.obter_ou_criar_cliente(telefone,nome)
        with self.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("INSERT INTO leads(telefone,nome,ramo,cidade,servico_interesse,cliente_id,detalhes) VALUES (%s,%s,%s,%s,%s,%s,%s)",(cli["telefone"],nome,ramo,cidade,servico_interesse,cli["id"],json.dumps(detalhes or {},ensure_ascii=False))); lid=cur.lastrowid
            conn.commit(); return lid
    def atualizar_lead(self, lead_id, **kw):
        if "detalhes" in kw: kw["detalhes"]=json.dumps(kw["detalhes"],ensure_ascii=False)
        cols=[k for k in ("nome","ramo","cidade","servico_interesse","status","detalhes","presenca","objetivo","tipo_atendimento","dor","destino","faixa_investimento") if k in kw]
        if not cols: return False
        with self.conectar() as conn:
            with conn.cursor() as cur: cur.execute(f"UPDATE leads SET {','.join(c+'=%s' for c in cols)} WHERE id=%s", tuple(kw[c] for c in cols)+(lead_id,))
            conn.commit(); return True
    def lead_por_telefone(self, telefone):
        tel="".join(c for c in (telefone or "") if c.isdigit())
        with self.conectar() as conn:
            with conn.cursor() as cur: cur.execute("SELECT * FROM leads WHERE telefone=%s ORDER BY id DESC LIMIT 1",(tel,)); return cur.fetchone()
    # agendamentos
    def criar_agendamento(self, nome, telefone, tipo, data, horario):
        cli=self.obter_ou_criar_cliente(telefone,nome)
        codigo = tipo.get("id") if isinstance(tipo,dict) else str(tipo)
        try:
            with self.conectar() as conn:
                with conn.cursor() as cur:
                    cur.execute("SELECT id FROM servicos WHERE codigo=%s",(codigo,)); s=cur.fetchone(); sid=s["id"] if s else None
                    h = horario if len(str(horario))>5 else str(horario)+":00"
                    cur.execute("INSERT INTO agendamentos(cliente_id,servico_id,data,horario) VALUES (%s,%s,%s,%s)",(cli["id"],sid,data,h)); nid=cur.lastrowid
                conn.commit(); return nid
        except pymysql.err.IntegrityError:
            logger.warning("vaga ocupada data=%s horario=%s",data,horario); return None
    def buscar_agendamento(self, agendamento_id):
        with self.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT a.*, c.telefone, c.nome, s.nome AS tipo_nome, s.codigo AS tipo_id FROM agendamentos a JOIN clientes c ON c.id=a.cliente_id LEFT JOIN servicos s ON s.id=a.servico_id WHERE a.id=%s",(agendamento_id,)); return cur.fetchone()
    def agendamentos_do_cliente(self, telefone, so_futuros=True):
        tel="".join(c for c in (telefone or "") if c.isdigit())
        sql="SELECT a.*, s.nome AS tipo_nome, s.codigo AS tipo_id, DATE_FORMAT(a.data,'%%Y-%%m-%%d') AS data, TIME_FORMAT(a.horario,'%%H:%%i') AS horario FROM agendamentos a JOIN clientes c ON c.id=a.cliente_id LEFT JOIN servicos s ON s.id=a.servico_id WHERE c.telefone=%s AND a.status='ativo'"
        if so_futuros: sql+=" AND a.data >= CURDATE()"
        sql+=" ORDER BY a.data, a.horario"
        with self.conectar() as conn:
            with conn.cursor() as cur: cur.execute(sql,(tel,)); return cur.fetchall()
    def horarios_ocupados(self, data):
        with self.conectar() as conn:
            with conn.cursor() as cur: cur.execute("SELECT TIME_FORMAT(horario,'%%H:%%i') AS h FROM agendamentos WHERE data=%s AND status='ativo'",(data,)); return {r["h"] for r in cur.fetchall()}
    def cancelar_agendamento(self, agendamento_id, telefone):
        tel="".join(c for c in (telefone or "") if c.isdigit())
        with self.conectar() as conn:
            with conn.cursor() as cur: n=cur.execute("UPDATE agendamentos a JOIN clientes c ON c.id=a.cliente_id SET a.status='cancelado' WHERE a.id=%s AND c.telefone=%s AND a.status='ativo'",(agendamento_id,tel))
            conn.commit(); return n==1
    def remarcar_agendamento(self, agendamento_id, telefone, nova_data, novo_horario):
        tel="".join(c for c in (telefone or "") if c.isdigit())
        try:
            with self.conectar() as conn:
                with conn.cursor() as cur:
                    h=novo_horario if len(str(novo_horario))>5 else str(novo_horario)+":00"
                    n=cur.execute("UPDATE agendamentos a JOIN clientes c ON c.id=a.cliente_id SET a.data=%s,a.horario=%s WHERE a.id=%s AND c.telefone=%s AND a.status='ativo'",(nova_data,h,agendamento_id,tel))
                conn.commit(); return n==1
        except pymysql.err.IntegrityError: return False
    # conversas
    def carregar_conversa(self, telefone):
        tel="".join(c for c in (telefone or "") if c.isdigit())
        with self.conectar() as conn:
            with conn.cursor() as cur: cur.execute("SELECT etapa,dados FROM conversas WHERE telefone=%s",(tel,)); r=cur.fetchone()
        if not r: return "inicio", {}
        dados=r["dados"]
        if isinstance(dados,str): dados=json.loads(dados or "{}")
        return r["etapa"], dados or {}
    def salvar_conversa(self, telefone, etapa, dados):
        tel="".join(c for c in (telefone or "") if c.isdigit())
        enviada = 1 if etapa == "sessao_encerrada" else 0
        with self.conectar() as conn:
            with conn.cursor() as cur: cur.execute("INSERT INTO conversas(telefone,etapa,dados,ultima_atividade,inatividade_enviada) VALUES (%s,%s,%s,NOW(),%s) ON DUPLICATE KEY UPDATE etapa=VALUES(etapa),dados=VALUES(dados),ultima_atividade=NOW(),inatividade_enviada=VALUES(inatividade_enviada)",(tel,etapa,json.dumps(dados,ensure_ascii=False),enviada))
            conn.commit()
    # histórico, leads recentes, agendamentos de conversa e inatividade
    def registrar_historico(self, telefone, direcao, texto):
        tel="".join(c for c in (telefone or "") if c.isdigit())
        with self.conectar() as conn:
            with conn.cursor() as cur: cur.execute("INSERT INTO historico_mensagens(telefone,direcao,texto) VALUES (%s,%s,%s)",(tel,direcao,(texto or "")[:4000]))
            conn.commit()
    def historico(self, telefone, limite=10):
        tel="".join(c for c in (telefone or "") if c.isdigit())
        with self.conectar() as conn:
            with conn.cursor() as cur: cur.execute("SELECT direcao,texto,DATE_FORMAT(criado_em,'%%d/%%m %%H:%%i') AS quando FROM historico_mensagens WHERE telefone=%s ORDER BY id DESC LIMIT %s",(tel,limite)); return list(reversed(cur.fetchall()))
    def leads_recentes(self, limite=10):
        with self.conectar() as conn:
            with conn.cursor() as cur: cur.execute("SELECT * FROM leads ORDER BY id DESC LIMIT %s",(limite,)); return cur.fetchall()
    def criar_agendamento_conversa(self, telefone, nome, data, periodo, assunto):
        self.obter_ou_criar_cliente(telefone,nome)
        with self.conectar() as conn:
            with conn.cursor() as cur: cur.execute("INSERT INTO agendamentos_conversa(telefone,nome,data,periodo,assunto) VALUES (%s,%s,%s,%s,%s)",(telefone,nome,data,periodo,assunto)); nid=cur.lastrowid
            conn.commit(); return nid
    def buscar_agendamento_conversa(self, codigo):
        with self.conectar() as conn:
            with conn.cursor() as cur: cur.execute("SELECT *, DATE_FORMAT(data,'%%Y-%%m-%%d') AS data FROM agendamentos_conversa WHERE id=%s",(codigo,)); return cur.fetchone()
    def confirmar_agendamento_conversa(self, codigo, horario):
        with self.conectar() as conn:
            with conn.cursor() as cur: n=cur.execute("UPDATE agendamentos_conversa SET horario_exato=%s,status='confirmado' WHERE id=%s AND status='pendente'",(horario,codigo))
            conn.commit(); return n==1
    def agendamentos_conversa(self, limite=20):
        with self.conectar() as conn:
            with conn.cursor() as cur: cur.execute("SELECT *, DATE_FORMAT(data,'%%Y-%%m-%%d') AS data, TIME_FORMAT(horario_exato,'%%H:%%i') AS horario_exato FROM agendamentos_conversa WHERE status IN ('pendente','confirmado') ORDER BY data,id LIMIT %s",(limite,)); return cur.fetchall()
    def resumo_contagem(self, dias=7):
        with self.conectar() as conn:
            with conn.cursor() as cur:
                cur.execute("SELECT servico_interesse, COUNT(*) AS n FROM leads WHERE criado_em >= DATE_SUB(NOW(), INTERVAL %s DAY) GROUP BY servico_interesse",(dias,)); por={r["servico_interesse"]:r["n"] for r in cur.fetchall()}
                cur.execute("SELECT COUNT(*) AS n FROM leads WHERE criado_em >= DATE_SUB(NOW(), INTERVAL %s DAY) AND status='novo'",(dias,)); novos=cur.fetchone()["n"]
                cur.execute("SELECT COUNT(*) AS n FROM agendamentos_conversa WHERE status IN ('pendente','confirmado')"); ags=cur.fetchone()["n"]
        return {"novos":novos,"site_profissional":por.get("site_profissional",0),"atendente_whatsapp":por.get("atendente_whatsapp",0),"meta_ads":por.get("meta_ads",0),"agendamentos":ags}
    def conversas_para_inatividade(self):
        with self.conectar() as conn:
            with conn.cursor() as cur: cur.execute("SELECT telefone,etapa,dados FROM conversas WHERE etapa NOT IN ('inicio','concluido','sessao_encerrada') AND COALESCE(inatividade_enviada,0)=0 AND ultima_atividade IS NOT NULL AND ultima_atividade <= DATE_SUB(NOW(), INTERVAL %s SECOND)",(int(self.cfg.inatividade_segundos),)); rows=cur.fetchall()
        out=[]
        for r in rows:
            d=r["dados"]
            if isinstance(d,str): d=json.loads(d or "{}")
            out.append((r["telefone"], r["etapa"], d or {}))
        return out
    def marcar_encerramento_inatividade(self, telefone, etapa):
        tel="".join(c for c in (telefone or "") if c.isdigit())
        with self.conectar() as conn:
            with conn.cursor() as cur: n=cur.execute("UPDATE conversas SET etapa='sessao_encerrada',inatividade_enviada=1 WHERE telefone=%s AND etapa=%s AND COALESCE(inatividade_enviada,0)=0",(tel,etapa))
            conn.commit(); return n==1

banco = BancoDeDados()
db = banco
Database = BancoDeDados
def conectar(): return banco.conectar()
def init_db(): return banco.init_db()
def ja_processou(m): return banco.ja_processou(m)
def marcar_processada(m): return banco.marcar_processada(m)
def criar_agendamento(n,t,tipo,d,h): return banco.criar_agendamento(n,t,tipo,d,h)
def buscar_agendamento(i): return banco.buscar_agendamento(i)
def agendamentos_do_cliente(t,so=True): return banco.agendamentos_do_cliente(t,so)
def horarios_ocupados(d): return banco.horarios_ocupados(d)
def cancelar_agendamento(i,t): return banco.cancelar_agendamento(i,t)
def remarcar_agendamento(i,t,d,h): return banco.remarcar_agendamento(i,t,d,h)
