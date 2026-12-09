-- DDL do Modelo Dimensional — MercadoFácil

CREATE TABLE IF NOT EXISTS dim_produto (
    sk_produto BIGINT NOT NULL,
    product_id BIGINT NOT NULL,
    category VARCHAR(64),
    brand VARCHAR(64),
    title VARCHAR(255),
    CONSTRAINT pk_dim_produto PRIMARY KEY (sk_produto)
);

CREATE TABLE IF NOT EXISTS dim_usuario (
    sk_usuario BIGINT NOT NULL,
    user_id BIGINT NOT NULL,
    user_bucket INT,
    CONSTRAINT pk_dim_usuario PRIMARY KEY (sk_usuario)
);

CREATE TABLE IF NOT EXISTS dim_tempo (
    sk_tempo INT NOT NULL,
    data_completa DATE NOT NULL,
    ano INT NOT NULL,
    mes INT NOT NULL,
    dia INT NOT NULL,
    dia_da_semana VARCHAR(16) NOT NULL,
    dt VARCHAR(10) NOT NULL,
    CONSTRAINT pk_dim_tempo PRIMARY KEY (sk_tempo)
);

CREATE TABLE IF NOT EXISTS dim_tipo_evento (
    sk_tipo_evento INT NOT NULL,
    event_type VARCHAR(32) NOT NULL,
    event_type_idx INT,
    CONSTRAINT pk_dim_tipo_evento PRIMARY KEY (sk_tipo_evento)
);

CREATE TABLE IF NOT EXISTS fato_eventos_mercadofacil (
    event_id VARCHAR(64) NOT NULL,
    sk_produto BIGINT NOT NULL,
    sk_usuario BIGINT NOT NULL,
    sk_tempo INT NOT NULL,
    sk_tipo_evento INT NOT NULL,
    quantidade INT NOT NULL,
    preco_unitario DECIMAL(12, 2),
    valor_evento DECIMAL(12, 2),
    dt VARCHAR(10) NOT NULL,
    CONSTRAINT fk_fato_produto FOREIGN KEY (sk_produto) REFERENCES dim_produto (sk_produto),
    CONSTRAINT fk_fato_usuario FOREIGN KEY (sk_usuario) REFERENCES dim_usuario (sk_usuario),
    CONSTRAINT fk_fato_tempo FOREIGN KEY (sk_tempo) REFERENCES dim_tempo (sk_tempo),
    CONSTRAINT fk_fato_tipo_evento FOREIGN KEY (sk_tipo_evento) REFERENCES dim_tipo_evento (sk_tipo_evento)
);

-- Pergunta de negócio: qual é a receita total gerada por categoria de produto
-- a cada mês considerando apenas compras (purchase)?
SELECT
    p.category,
    t.ano,
    t.mes,
    COUNT(*) AS total_compras,
    SUM(COALESCE(f.valor_evento, 0)) AS receita_total
FROM fato_eventos_mercadofacil f
JOIN dim_produto p
    ON f.sk_produto = p.sk_produto
JOIN dim_tempo t
    ON f.sk_tempo = t.sk_tempo
JOIN dim_tipo_evento e
    ON f.sk_tipo_evento = e.sk_tipo_evento
WHERE e.event_type = 'purchase'
GROUP BY
    p.category,
    t.ano,
    t.mes
ORDER BY
    t.ano,
    t.mes,
    receita_total DESC;

