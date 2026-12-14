-- BrunoDev Atendente - MySQL Azure (referencia, tambem em database.py)
CREATE TABLE IF NOT EXISTS clientes (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  nome VARCHAR(120) NULL,
  telefone VARCHAR(20) NOT NULL,
  criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  atualizado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY ux_clientes_telefone (telefone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS servicos (
  id INT UNSIGNED NOT NULL AUTO_INCREMENT,
  codigo VARCHAR(50) NOT NULL,
  nome VARCHAR(120) NOT NULL,
  descricao TEXT NULL,
  duracao_min INT NOT NULL DEFAULT 60,
  ativo TINYINT(1) NOT NULL DEFAULT 1,
  PRIMARY KEY (id),
  UNIQUE KEY ux_servicos_codigo (codigo)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS leads (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  nome VARCHAR(120) NULL,
  telefone VARCHAR(20) NOT NULL,
  ramo VARCHAR(120) NULL,
  cidade VARCHAR(120) NULL,
  servico_interesse VARCHAR(50) NULL,
  status ENUM('novo','contatado','qualificado','proposta','fechado','perdido') NOT NULL DEFAULT 'novo',
  cliente_id BIGINT UNSIGNED NULL,
  criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  atualizado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  KEY ix_leads_telefone (telefone),
  KEY ix_leads_status (status),
  CONSTRAINT fk_leads_cliente FOREIGN KEY (cliente_id) REFERENCES clientes(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS agendamentos (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT,
  cliente_id BIGINT UNSIGNED NOT NULL,
  servico_id INT UNSIGNED NULL,
  data DATE NOT NULL,
  horario TIME NOT NULL,
  status ENUM('ativo','cancelado','concluido') NOT NULL DEFAULT 'ativo',
  slot_ativo VARCHAR(32) GENERATED ALWAYS AS (CASE WHEN status='ativo' THEN CONCAT(data,' ',horario) ELSE NULL END) STORED,
  criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id),
  UNIQUE KEY ux_agenda_slot_ativo (slot_ativo),
  KEY ix_agenda_cliente (cliente_id),
  CONSTRAINT fk_agenda_cliente FOREIGN KEY (cliente_id) REFERENCES clientes(id),
  CONSTRAINT fk_agenda_servico FOREIGN KEY (servico_id) REFERENCES servicos(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS mensagens_processadas (
  message_id VARCHAR(128) NOT NULL,
  telefone VARCHAR(20) NULL,
  criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (message_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE IF NOT EXISTS conversas (
  telefone VARCHAR(20) NOT NULL,
  etapa VARCHAR(60) NOT NULL DEFAULT 'inicio',
  dados JSON NULL,
  atualizado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (telefone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Migração da conversa por camadas (segura e reversível, aplicada também em database.py)
-- Para voltar atrás: DROP TABLE agendamentos_conversa; DROP TABLE historico_mensagens;
-- ALTER TABLE leads DROP COLUMN detalhes, DROP COLUMN presenca, DROP COLUMN objetivo,
--   DROP COLUMN tipo_atendimento, DROP COLUMN dor, DROP COLUMN destino, DROP COLUMN faixa_investimento;
-- ALTER TABLE conversas DROP COLUMN ultima_atividade, DROP COLUMN inatividade_enviada;
CREATE TABLE IF NOT EXISTS agendamentos_conversa (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT, telefone VARCHAR(20) NOT NULL, nome VARCHAR(120) NULL,
  data DATE NULL, periodo VARCHAR(20) NULL, assunto VARCHAR(160) NULL, horario_exato TIME NULL,
  status ENUM('pendente','confirmado','cancelado') NOT NULL DEFAULT 'pendente',
  criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  atualizado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  PRIMARY KEY (id), KEY ix_agconv_telefone (telefone), KEY ix_agconv_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
CREATE TABLE IF NOT EXISTS historico_mensagens (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT, telefone VARCHAR(20) NOT NULL,
  direcao ENUM('recebida','enviada') NOT NULL, texto TEXT NULL,
  criado_em TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  PRIMARY KEY (id), KEY ix_hist_telefone (telefone)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;
