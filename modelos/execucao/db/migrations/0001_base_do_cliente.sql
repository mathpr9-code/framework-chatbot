-- Modelo de dados do chatbot: o que ele responde e o que ele coleta (docs/data/modelo.md).
-- SQL padrão: roda em Postgres e em SQLite. Tudo é gerado do campo de prompt; ninguém edita estas tabelas à mão.
-- Dono, responsável e data podem faltar na resposta: ela é dita, com aviso, e o teste de alcance não deixa passar no gate.

CREATE TABLE chatbot (
    empresa BIGINT NOT NULL,
    chatbot BIGINT NOT NULL,
    PRIMARY KEY (empresa, chatbot)
);

-- Uma linha por bloco, por pergunta frequente e por item de catálogo do SOBRE A EMPRESA.
CREATE TABLE resposta (
    empresa       BIGINT NOT NULL,
    chatbot       BIGINT NOT NULL,
    id            TEXT NOT NULL,
    ordem         INTEGER NOT NULL,
    titulo        TEXT NOT NULL CHECK (titulo <> ''),
    texto         TEXT NOT NULL CHECK (texto <> ''),
    dono          TEXT CHECK (dono <> ''),              -- quem decide
    responsavel   TEXT CHECK (responsavel <> ''),       -- quem mantém em dia
    atualizado_em DATE,
    valido_ate    DATE,                                 -- vazio: vale até ser trocada
    PRIMARY KEY (empresa, chatbot, id),
    FOREIGN KEY (empresa, chatbot) REFERENCES chatbot (empresa, chatbot),
    CHECK (valido_ate >= atualizado_em)
);

-- O que se coleta. Dado sem campo personalizado na Desk vai só para a nota interna.
CREATE TABLE campo (
    empresa     BIGINT NOT NULL,
    chatbot     BIGINT NOT NULL,
    id          TEXT NOT NULL,                          -- ID do campo personalizado, ou o nome do dado do catálogo
    dado        TEXT CHECK (dado <> ''),                -- dado do catálogo ligado ao campo (CNPJ, CPF...)
    destino     TEXT NOT NULL CHECK (destino IN ('campo', 'nota')),
    classificar BOOLEAN NOT NULL,                       -- preenchido pela conversa, sem perguntar
    PRIMARY KEY (empresa, chatbot, id),
    FOREIGN KEY (empresa, chatbot) REFERENCES chatbot (empresa, chatbot)
);

CREATE TABLE assunto (
    empresa BIGINT NOT NULL,
    chatbot BIGINT NOT NULL,
    id      TEXT NOT NULL CHECK (id <> ''),
    setor   TEXT NOT NULL CHECK (setor <> ''),
    PRIMARY KEY (empresa, chatbot, id),
    FOREIGN KEY (empresa, chatbot) REFERENCES chatbot (empresa, chatbot)
);

-- O que cada assunto pede ao cliente ou marca sozinho, na ordem.
CREATE TABLE coleta (
    empresa     BIGINT NOT NULL,
    chatbot     BIGINT NOT NULL,
    assunto_id  TEXT NOT NULL,
    campo_id    TEXT NOT NULL,
    modo        TEXT NOT NULL CHECK (modo IN ('pedir', 'marcar')),
    ordem       INTEGER NOT NULL,
    obrigatorio BOOLEAN NOT NULL,
    opcao       TEXT CHECK (opcao <> ''),
    PRIMARY KEY (empresa, chatbot, assunto_id, campo_id),
    FOREIGN KEY (empresa, chatbot, assunto_id) REFERENCES assunto (empresa, chatbot, id),
    FOREIGN KEY (empresa, chatbot, campo_id) REFERENCES campo (empresa, chatbot, id),
    CHECK ((modo = 'marcar') = (opcao IS NOT NULL))
);

-- A leitura da máquina. Ninguém consulta as tabelas: o Investigar lê `leitura_resposta`, a coleta lê `leitura_coleta`.
CREATE VIEW leitura_resposta AS
SELECT empresa, chatbot, id, titulo, texto, dono, responsavel, atualizado_em, valido_ate, ordem
  FROM resposta;

CREATE VIEW leitura_coleta AS
SELECT o.empresa, o.chatbot, o.assunto_id, o.campo_id, c.dado, c.destino, o.modo, o.obrigatorio, o.opcao, o.ordem
  FROM coleta o
  JOIN campo c ON c.empresa = o.empresa AND c.chatbot = o.chatbot AND c.id = o.campo_id;
