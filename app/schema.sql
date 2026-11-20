PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS cliente (
    id_cliente INTEGER PRIMARY KEY AUTOINCREMENT,
    nome       TEXT NOT NULL,
    email      TEXT NOT NULL,
    telefone   TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS mudanca (
    id_mudanca      INTEGER PRIMARY KEY AUTOINCREMENT,
    id_cliente      INTEGER NOT NULL REFERENCES cliente(id_cliente) ON DELETE CASCADE,
    morada_origem   TEXT NOT NULL,
    morada_destino  TEXT NOT NULL,
    data_pretendida TEXT NOT NULL            -- formato ISO AAAA-MM-DD
);

CREATE TABLE IF NOT EXISTS divisao (
    id_divisao INTEGER PRIMARY KEY AUTOINCREMENT,
    id_mudanca INTEGER NOT NULL REFERENCES mudanca(id_mudanca) ON DELETE CASCADE,
    nome       TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS objeto (
    id_objeto             INTEGER PRIMARY KEY AUTOINCREMENT,
    id_divisao            INTEGER NOT NULL REFERENCES divisao(id_divisao) ON DELETE CASCADE,
    descricao             TEXT NOT NULL,
    quantidade            INTEGER NOT NULL CHECK (quantidade >= 1),
    necessita_desmontagem INTEGER NOT NULL DEFAULT 0 CHECK (necessita_desmontagem IN (0, 1)),
    fragil                INTEGER NOT NULL DEFAULT 0 CHECK (fragil IN (0, 1))
);

CREATE TABLE IF NOT EXISTS orcamento (
    id_orcamento     INTEGER PRIMARY KEY AUTOINCREMENT,
    numero_orcamento TEXT NOT NULL UNIQUE,
    id_mudanca       INTEGER NOT NULL REFERENCES mudanca(id_mudanca) ON DELETE CASCADE,
    tempo_estimado   INTEGER NOT NULL,       -- em minutos
    preco_hora       REAL NOT NULL,
    subtotal         REAL NOT NULL,
    taxa_iva         REAL NOT NULL,          -- fração (0.23 = 23 %)
    valor_iva        REAL NOT NULL,
    total            REAL NOT NULL,
    estado           TEXT NOT NULL DEFAULT 'Pendente',
    data_criacao     TEXT NOT NULL
);
