# Dados

- `raw/`: arquivos originais e imutáveis do IEEE-CIS.
- `interim/`: Parquet normalizado, banco DuckDB local e junções técnicas.
- `processed/`: features, scores e tabelas exportáveis ao Power BI.
- `samples/`: pequenas amostras locais para inspeção e colaboração.
- `external/`: tabelas externas futuras, como custos e regras de negócio.

Os dados são ignorados pelo Git. Somente os arquivos `.gitkeep` permanecem no repositório.

Fluxo detalhado: [`../docs/local_data_workflow.md`](../docs/local_data_workflow.md).
