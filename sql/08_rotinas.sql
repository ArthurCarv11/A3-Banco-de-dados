-- =============================================================================
--  UNIFACS — Projeto Integrador de Banco de Dados — A3
--  Time Índice — Grupo 4 | Cenário: USUPORT
--  Arquivo: 08_rotinas.sql — rotinas armazenadas no banco (versão 2)
-- -----------------------------------------------------------------------------
--  1. sp_excluir_acidente  (parte 4) — exclusão completa de um acidente
--  2. triggers de pessoa   (parte 5) — reclassificação automática do acidente
--
--  COMO EXECUTAR: sempre pelo cliente "mysql" e como root, a partir da raiz:
--     sudo mysql --default-character-set=utf8mb4 < sql/08_rotinas.sql   (VM)
--  * DELIMITER é um comando do cliente "mysql": ele troca o fim de comando de
--    ";" para "$$", para que os ";" de DENTRO da rotina não a encerrem.
--  * Rode DEPOIS da carga (03): rotinas e triggers não podem existir durante
--    a carga em massa (a trigger dispararia 179 mil vezes).
-- =============================================================================

USE usuport;

-- =============================================================================
-- 1. sp_excluir_acidente — exclusão física de um acidente e dependentes
-- -----------------------------------------------------------------------------
--  Por que procedure: a regra "apagar os filhos antes do pai, numa transação"
--  passa a existir num lugar só — o banco. O app, o DBeaver e qualquer outro
--  cliente usam a MESMA regra com um único comando: CALL.
--
--  Parâmetros:
--    p_id            id do acidente
--    p_permitir_prf  FALSE = só apaga acidentes criados pelo sistema
--                    (id >= 9.000.001); TRUE = permite apagar um registro
--                    original da PRF (a tela pede confirmação extra)
--  Devolve uma linha com quantas linhas cada tabela perdeu.
--
--  Decisões técnicas:
--    * SQL SECURITY INVOKER: roda com os privilégios de quem chama. O
--      usuport_app só precisa de DELETE (já tem) + EXECUTE.
--    * EXIT HANDLER: qualquer erro → ROLLBACK e RESIGNAL (o erro original
--      chega ao app). Nada fica apagado pela metade.
--    * SELECT ... FOR UPDATE trava a linha do acidente: ninguém consegue
--      inserir uma pessoa/veículo nele enquanto a exclusão acontece.
--    * Quem chama NÃO deve abrir outra transação por fora: o START
--      TRANSACTION daqui faria COMMIT implícito do que estivesse aberto.
-- =============================================================================
DROP PROCEDURE IF EXISTS sp_excluir_acidente;

DELIMITER $$
CREATE PROCEDURE sp_excluir_acidente(IN p_id INT UNSIGNED, IN p_permitir_prf BOOLEAN)
    MODIFIES SQL DATA
    SQL SECURITY INVOKER
    COMMENT 'Exclui um acidente e todos os dependentes numa transação (filhos antes do pai)'
BEGIN
    DECLARE v_pessoas, v_veiculos, v_causas, v_tipos, v_tracados, v_acidente INT DEFAULT 0;
    DECLARE v_existe INT DEFAULT 0;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;            -- devolve o erro original a quem chamou
    END;

    -- Trava de segurança: registros originais da PRF só com permissão explícita.
    IF p_id < 9000001 AND NOT COALESCE(p_permitir_prf, FALSE) THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = 'Registro original da PRF: confirme a exclusão (p_permitir_prf = TRUE).';
    END IF;

    START TRANSACTION;

    -- Trava a linha do acidente até o COMMIT (leitura com FOR UPDATE) e
    -- confere se ele existe.
    SELECT COUNT(*) INTO v_existe FROM acidente WHERE id = p_id FOR UPDATE;
    IF v_existe = 0 THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = 'Acidente inexistente.';
    END IF;

    -- Filhos antes do pai (as FKs são RESTRICT). pessoa antes de veiculo,
    -- porque pessoa referencia veiculo (FK composta).
    DELETE FROM pessoa           WHERE id_acidente = p_id;  SET v_pessoas  = ROW_COUNT();
    DELETE FROM veiculo          WHERE id_acidente = p_id;  SET v_veiculos = ROW_COUNT();
    DELETE FROM causa_acidente   WHERE id_acidente = p_id;  SET v_causas   = ROW_COUNT();
    DELETE FROM acidente_tipo    WHERE id_acidente = p_id;  SET v_tipos    = ROW_COUNT();
    DELETE FROM acidente_tracado WHERE id_acidente = p_id;  SET v_tracados = ROW_COUNT();
    DELETE FROM acidente         WHERE id          = p_id;  SET v_acidente = ROW_COUNT();

    COMMIT;

    SELECT v_pessoas  AS pessoa,
           v_veiculos AS veiculo,
           v_causas   AS causa_acidente,
           v_tipos    AS acidente_tipo,
           v_tracados AS acidente_tracado,
           v_acidente AS acidente;
END$$
DELIMITER ;

-- -----------------------------------------------------------------------------
-- 1.1 Demonstração: cria um acidente mínimo de teste e o exclui com CALL.
-- -----------------------------------------------------------------------------
START TRANSACTION;
INSERT INTO acidente (data, horario, br, km, sentido, tipo_pista, uso_solo, classificacao,
                      latitude, longitude, condicao_meteorologica, fase_dia, id_cidade, id_uop)
VALUES ('2024-12-22', '10:00:00', 324, 600.0, 'Crescente', 'Dupla', 'Urbano', 'Sem Vítimas',
        -12.9000000000, -38.4500000000, 'Sol', 'Pleno Dia',
        (SELECT id FROM cidade WHERE nome = 'SALVADOR' AND uf = 'BA'),
        (SELECT id FROM uop    WHERE sigla = 'UOP01-DEL01-BA'));
SET @id_demo = LAST_INSERT_ID();
INSERT INTO causa_acidente (id_acidente, id_causa, principal)
SELECT @id_demo, id, TRUE FROM causa WHERE descricao = 'Animais na Pista';
INSERT INTO acidente_tipo (id_acidente, ordem, id_tipo)
SELECT @id_demo, 1, id FROM tipo_acidente WHERE descricao = 'Atropelamento de Animal';
INSERT INTO acidente_tracado (id_acidente, tracado) VALUES (@id_demo, 'Reta');
INSERT INTO veiculo (id_acidente, id_tipo_veiculo, marca, ano_fabricacao)
SELECT @id_demo, id, 'FIAT/STRADA', 2022 FROM tipo_veiculo WHERE descricao = 'Caminhonete';
INSERT INTO pessoa (id_acidente, id_veiculo, tipo_envolvido, estado_fisico, idade, sexo)
VALUES (@id_demo, LAST_INSERT_ID(), 'Condutor', 'Ileso', 45, 'Masculino');
COMMIT;

SELECT 'antes do CALL' AS momento, @id_demo AS id_acidente,
       (SELECT COUNT(*) FROM pessoa WHERE id_acidente = @id_demo) AS pessoas;

CALL sp_excluir_acidente(@id_demo, FALSE);

SELECT 'depois do CALL' AS momento, @id_demo AS id_acidente,
       (SELECT COUNT(*) FROM acidente WHERE id = @id_demo) AS acidente,
       (SELECT COUNT(*) FROM pessoa   WHERE id_acidente = @id_demo) AS pessoas;

-- Comandos que DEVEM falhar (descomente um por vez no cliente mysql):
-- 1.2 Registro original da PRF sem permissão
--     → ERROR 1644 (45000): Registro original da PRF: confirme a exclusão ...
-- CALL sp_excluir_acidente(571772, FALSE);
-- 1.3 Acidente que não existe
--     → ERROR 1644 (45000): Acidente inexistente.
-- CALL sp_excluir_acidente(9999999, FALSE);
