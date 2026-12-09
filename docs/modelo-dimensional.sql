-- DDL do Modelo Dimensional — MercadoFácil

CREATE TABLE IF NOT EXISTS dim_produto (
    sk_produto BIGINT NOT NULL,
    product_id VARCHAR(64) NOT NULL,
    category VARCHAR(64),
    brand VARCHAR(64),
    title VARCHAR(255)
);

CREATE TABLE IF NOT EXISTS dim_usuario (
    sk_usuario BIGINT NOT NULL,
    user_id VARCHAR(64) NOT NULL,
    user_bucket VARCHAR(32)
);

CREATE TABLE IF NOT EXISTS dim_tempo (
    sk_tempo INT NOT NULL,
    data_completa DATE NOT NULL,
    ano INT NOT NULL,
    mes INT NOT NULL,
    dia INT NOT NULL,
    dia_da_semana VARCHAR(16) NOT NULL,
    dt VARCHAR(10) NOT NULL
);

CREATE TABLE IF NOT EXISTS dim_tipo_evento (
    sk_tipo_evento INT NOT NULL,
    event_type VARCHAR(32) NOT NULL,
    event_type_idx INT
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
    dt VARCHAR(10) NOT NULL
);

-- Consulta analítica: receita por categoria e mês (JOIN fato + dim_produto + dim_tempo)
SELECT
    p.category,
    t.ano,
    t.mes,
    COUNT(*) AS total_eventos,
    SUM(COALESCE(f.valor_evento, 0)) AS receita_total
FROM fato_eventos_mercadofacil f
JOIN dim_produto p
    ON f.sk_produto = p.sk_produto
JOIN dim_tempo t
    ON f.sk_tempo = t.sk_tempo
GROUP BY
    p.category,
    t.ano,
    t.mes
ORDER BY
    t.ano,
    t.mes,
    receita_total DESC;

