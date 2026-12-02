-- Esquema da base de dados (SQLite).
-- Idempotente: usa IF NOT EXISTS e nunca apaga dados existentes.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS cliente (
    id_cliente  INTEGER PRIMARY KEY AUTOINCREMENT,
    nome        TEXT NOT NULL,
    email       TEXT NOT NULL UNIQUE COLLATE NOCASE,
    telefone    TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS mudanca (
    id_mudanca       INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente       INTEGER NOT NULL
                     REFERENCES cliente (id_cliente) ON DELETE CASCADE,
    morada_origem    TEXT NOT NULL,
    morada_destino   TEXT NOT NULL,
    data_pretendida  TEXT NOT NULL              -- AAAA-MM-DD
);

CREATE TABLE IF NOT EXISTS divisao (
    id_divisao  INTEGER PRIMARY KEY AUTOINCREMENT,
    id_mudanca  INTEGER NOT NULL
                REFERENCES mudanca (id_mudanca) ON DELETE CASCADE,
    nome        TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS objeto (
    id_objeto              INTEGER PRIMARY KEY AUTOINCREMENT,
    id_divisao             INTEGER NOT NULL
                           REFERENCES divisao (id_divisao) ON DELETE CASCADE,
    descricao              TEXT NOT NULL,
    quantidade             INTEGER NOT NULL CHECK (quantidade >= 1),
    necessita_desmontagem  INTEGER NOT NULL DEFAULT 0
                           CHECK (necessita_desmontagem IN (0, 1)),
    fragil                 INTEGER NOT NULL DEFAULT 0
                           CHECK (fragil IN (0, 1))
);

CREATE TABLE IF NOT EXISTS orcamento (
    id_orcamento      INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_orcamento  TEXT UNIQUE,                -- ORC-AAAA-NNNNN
    id_mudanca        INTEGER NOT NULL
                      REFERENCES mudanca (id_mudanca) ON DELETE CASCADE,
    tempo_estimado    INTEGER NOT NULL CHECK (tempo_estimado >= 0),  -- minutos
    preco_hora        TEXT NOT NULL,              -- Decimal guardado como texto
    subtotal          TEXT NOT NULL,
    taxa_iva          TEXT NOT NULL,              -- fração, ex.: 0.23
    valor_iva         TEXT NOT NULL,
    total             TEXT NOT NULL,
    estado            TEXT NOT NULL DEFAULT 'Pendente'
                      CHECK (estado IN ('Pendente', 'Aceite', 'Recusado')),
    data_criacao      TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
);

CREATE INDEX IF NOT EXISTS idx_mudanca_cliente  ON mudanca (id_cliente);
CREATE INDEX IF NOT EXISTS idx_divisao_mudanca  ON divisao (id_mudanca);
CREATE INDEX IF NOT EXISTS idx_objeto_divisao   ON objeto (id_divisao);
CREATE INDEX IF NOT EXISTS idx_orcamento_mudanca ON orcamento (id_mudanca);
