# Auditoria inicial — Identity

## Resumo

- Treino: **144,233 linhas × 41 colunas**.
- Teste: **141,907 linhas × 41 colunas**.
- `TransactionID` é único e não nulo nos dois arquivos.
- Não existem linhas exatamente duplicadas.
- Não existe sobreposição de `TransactionID` entre treino e teste.
- Após converter `id-XX` para `id_XX`, os schemas ficam equivalentes.

## Achado crítico de schema

O treino usa nomes como `id_01`; o teste usa `id-01`. A normalização é obrigatória antes de concatenar, comparar ou aplicar o pipeline de features.

## Alta esparsidade

| column   |   null_rate |
|:---------|------------:|
| id_24    |    0.967088 |
| id_25    |    0.964419 |
| id_07    |    0.964259 |
| id_08    |    0.964259 |
| id_21    |    0.964231 |
| id_26    |    0.964204 |
| id_22    |    0.964162 |
| id_23    |    0.964162 |
| id_27    |    0.964162 |

Essas colunas não serão removidas automaticamente. Primeiro verificaremos poder preditivo, estabilidade e disponibilidade no cenário online.

## Maiores diferenças de missingness treino × teste

| column   |   train_null_rate |   test_null_rate |   null_rate_abs_diff |
|:---------|------------------:|-----------------:|---------------------:|
| id_14    |         0.445037  |        0.497157  |            0.0521197 |
| id_18    |         0.687221  |        0.641491  |            0.0457308 |
| id_32    |         0.462079  |        0.501991  |            0.039912  |
| id_30    |         0.462224  |        0.502075  |            0.039851  |
| id_13    |         0.117262  |        0.0818917 |            0.03537   |
| id_34    |         0.46056   |        0.491392  |            0.0308319 |
| id_28    |         0.0225677 |        0.0361434 |            0.0135757 |
| id_11    |         0.0225677 |        0.0361434 |            0.0135757 |

A diferença sugere mudança de composição ou coleta entre os períodos. O efeito será medido durante validação temporal e monitoramento de drift.

## Riscos para modelagem

1. Categorias novas no teste, principalmente em `DeviceInfo`, `id_33`, `id_31` e `id_30`.
2. Missingness potencialmente informativa, mas também sujeita a drift.
3. Encoding deve aceitar valores desconhecidos.
4. O join com transações precisa preservar o grão de uma transação por `TransactionID`.
