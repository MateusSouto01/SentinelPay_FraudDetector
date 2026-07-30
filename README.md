# SentinelPay — Inteligência Antifraude para Transações Digitais

## Briefing executivo

Fraudes em meios de pagamento representam um problema de alto impacto financeiro e operacional. Além da perda direta do valor transacionado, a empresa precisa lidar com chargebacks, custos de investigação, bloqueios indevidos, desgaste com clientes e aumento da complexidade das regras de prevenção.

O principal desafio não é apenas identificar quantas fraudes ocorreram, mas entender **onde o risco está concentrado**, quais transações devem ser priorizadas e quais sinais podem apoiar decisões de autenticação, revisão ou bloqueio.

O SentinelPay foi desenvolvido para transformar dados transacionais em uma visão estruturada de risco, combinando análise exploratória, inteligência de negócio e modelagem preditiva.

### Resultado geral da análise

| Indicador | Resultado aproximado |
|---|---:|
| Transações analisadas | 591 mil |
| Fraudes identificadas | 21 mil |
| Taxa geral de fraude | 3,5% |
| Valor fraudulento | 412 milhões |

Embora a fraude represente uma parcela minoritária do volume total, seu impacto financeiro é relevante e está concentrado em grupos específicos.

---

## Problema de negócio

Uma operação antifraude precisa equilibrar objetivos conflitantes:

- reduzir perdas financeiras;
- evitar bloqueios de clientes legítimos;
- priorizar corretamente as transações mais arriscadas;
- controlar o volume encaminhado para revisão manual;
- identificar mudanças no comportamento dos fraudadores;
- manter uma experiência de pagamento com baixa fricção.

Sem uma análise segmentada, a empresa corre dois riscos:

### Aprovar transações perigosas

Fraudes de alto valor ou alta frequência podem passar pelas regras existentes e gerar perdas financeiras, chargebacks e custos operacionais.

### Bloquear clientes legítimos

Regras excessivamente rígidas podem aumentar falsos positivos, interromper compras legítimas e prejudicar a experiência do cliente.

O problema central do projeto foi, portanto:

> Como identificar os segmentos com maior probabilidade e maior impacto de fraude, apoiando decisões mais eficientes de autenticação, revisão e bloqueio?

---

## Objetivo do projeto

O SentinelPay foi construído para:

- mensurar a exposição geral à fraude;
- identificar produtos e bandeiras de maior risco;
- comparar risco absoluto e proporcional;
- analisar padrões por dispositivo e tipo de cartão;
- detectar janelas temporais críticas;
- disponibilizar uma camada de investigação transacional;
- preparar os dados para modelagem preditiva;
- apoiar uma futura política de decisão baseada em score e impacto financeiro.

---

## Solução desenvolvida

A solução foi dividida em quatro componentes.

### 1. Preparação e consolidação dos dados

Foram integradas informações transacionais e de identidade, incluindo:

- valor da transação;
- produto;
- tipo e bandeira do cartão;
- dispositivo;
- presença de informações de identidade;
- horário e período relativo;
- classificação da transação.

### 2. Análise exploratória orientada ao negócio

A análise buscou responder:

- qual produto concentra maior risco;
- quais bandeiras possuem mais fraudes;
- quais bandeiras apresentam maior taxa proporcional;
- como o risco varia entre crédito e débito;
- como mobile e desktop se comportam;
- quais horários concentram maior incidência;
- quais segmentos combinam frequência e severidade financeira.

### 3. Dashboard executivo e investigativo

Foi desenvolvido um relatório em Power BI com cinco páginas:

- Visão Executiva;
- Perfil de Risco;
- Identidade e Dispositivo;
- Comportamento Temporal;
- Investigação.

### 4. Base para modelagem preditiva

O pipeline também prepara os dados para:

- treinamento de modelos;
- comparação de algoritmos;
- seleção de threshold;
- avaliação de falsos positivos e falsos negativos;
- mensuração de impacto financeiro;
- futura criação de API de scoring.

---

## Dashboard

<p align="center">
  <img src="docs/images/Visão_Executiva.png" alt="Visão_Executiva" width="100%">
</p>

O dashboard permite visualizar rapidamente:

- quantidade de transações;
- quantidade e taxa de fraude;
- valor fraudulento;
- evolução temporal;
- risco por produto;
- risco por bandeira;
- diferenças entre crédito e débito;
- comportamento por dispositivo;
- concentração de fraude por faixa de valor e horário.

### Perfil de risco

<p align="center">
  <img src="docs/images/Perfil_de_Risco.png" alt="Perfil_de_Risco" width="100%">
</p>

### Identidade e dispositivo

<p align="center">
  <img src="docs/images/Identidade_e_Dispositivo.png" alt="Identidade_e_Dispositivo" width="100%">
</p>

### Comportamento temporal

<p align="center">
  <img src="docs/images/Comportamento_Temporal.png" alt="Comportamento_Temporal" width="100%">
</p>

### Investigação transacional

<p align="center">
  <img src="docs/images/Investigação.png" alt="Investigação" width="100%">
</p>

---

## Principais insights

### Produto C concentra o maior risco financeiro

O Produto C apresentou o perfil mais crítico da base:

| Indicador | Resultado aproximado |
|---|---:|
| Transações | 68,5 mil |
| Fraudes | 8 mil |
| Taxa de fraude | 11,69% |
| Valor fraudulento | 357 milhões |
| Ticket médio fraudulento | 44,6 mil |

O problema não está somente na taxa. O Produto C combina:

- frequência elevada de fraude;
- volume transacional relevante;
- alto valor financeiro;
- ticket fraudulento muito superior aos demais produtos.

Esse segmento deve ser priorizado em autenticação reforçada, revisão manual e thresholds específicos.

> O código do produto é anonimizado. Portanto, o resultado representa associação histórica, não causalidade.

---

### Visa e Mastercard lideram em volume absoluto

Visa e Mastercard concentram a maior quantidade absoluta de fraudes.

Isso representa maior exposição operacional, mas deve ser analisado em conjunto com o volume total de transações dessas bandeiras.

Uma bandeira pode possuir muitas fraudes simplesmente porque processa uma parcela maior da base.

---

### Discover apresenta o maior risco proporcional

A Discover apresentou aproximadamente **7,7% de taxa de fraude**, o maior índice proporcional entre as bandeiras analisadas.

Esse resultado equivale a aproximadamente:

- 77 fraudes a cada 1.000 transações;
- 770 fraudes a cada 10.000 transações;
- 1 fraude a cada 13 transações.

A Discover não está concentrada no Produto C, indicando que seu risco não é apenas consequência do produto mais crítico da base.

A leitura executiva é:

> Visa e Mastercard concentram maior volume absoluto, enquanto a Discover apresenta o maior risco histórico por transação.

---

### Crédito apresenta maior risco que débito

As transações de crédito apresentaram taxa de fraude superior às operações de débito.

Esse comportamento pode estar associado a:

- compras não presenciais;
- credenciais comprometidas;
- tickets mais elevados;
- menor fricção no processo de autorização;
- concentração em produtos de maior risco.

A relação deve ser interpretada em conjunto com produto, bandeira, dispositivo e valor.

---

### Mobile e desktop indicam perfis diferentes

A análise sugere dois padrões operacionais.

#### Fraude pulverizada

Mais associada a:

- mobile;
- valores menores;
- maior quantidade de ocorrências;
- possível repetição ou fragmentação.

#### Fraude concentrada

Mais associada a:

- desktop;
- menor volume de ocorrências;
- tickets potencialmente maiores;
- maior impacto por evento.

Esse comportamento sugere que uma única política antifraude pode ser insuficiente para todos os canais.

---

### Janela temporal de maior risco

O heatmap identificou uma concentração recorrente de fraude entre as horas relativas **7 e 10**, com maior intensidade em algumas semanas.

Esse padrão pode estar associado a:

- atividade automatizada;
- diferenças de fuso horário;
- concentração de determinados produtos;
- alterações na composição do tráfego;
- janelas operacionais de maior exposição.

O horário deve funcionar como um sinal complementar, não como regra isolada.

---

### Identidade deve ser interpretada como contexto

Transações com informações de identidade disponíveis apresentaram taxa de fraude superior às transações sem identidade.

Isso não significa que a coleta de identidade aumenta o risco.

A explicação mais provável é que essas informações estejam disponíveis em fluxos ou produtos que já apresentam maior risco histórico.

Nesse caso, a variável atua como proxy de contexto operacional.

---

## Recomendações de negócio

### Para o Produto C

- aplicar autenticação reforçada;
- definir threshold específico;
- priorizar operações de alto valor;
- encaminhar casos críticos para revisão manual;
- considerar modelo dedicado ao segmento.

### Para a Discover

- analisar transações desktop separadamente;
- monitorar faixas de maior valor;
- revisar regras de autenticação;
- acompanhar a taxa proporcional de fraude;
- avaliar políticas específicas por dispositivo.

### Para mobile

- monitorar repetição de transações;
- analisar velocidade de tentativas;
- calcular valor acumulado em janelas curtas;
- identificar fragmentação de compras;
- exigir autenticação após comportamento atípico.

### Para desktop

- reforçar validação em tickets elevados;
- identificar dispositivos raros;
- analisar divergências de identidade;
- priorizar revisão em transações de maior severidade.

### Para a janela entre 7h e 10h

- intensificar o monitoramento;
- testar threshold mais conservador;
- analisar produto e dispositivo dentro da janela;
- reforçar a fila de revisão manual.

---

## Possíveis clusters de risco

### Cluster principal

```text
Produto C
+ crédito
+ mobile
+ ticket elevado
+ presença de identidade
+ janela entre 7h e 10h
```

### Cluster independente

```text
Discover
+ desktop
+ transações de maior valor
```

Essas combinações representam hipóteses de investigação e devem ser validadas com análise multivariada e modelagem.

---

# Parte técnica

## Dataset

Foi utilizado o dataset **IEEE-CIS Fraud Detection**, composto por bases transacionais e de identidade.

Principais grupos de variáveis:

- valor da transação;
- produto;
- cartão;
- endereço;
- e-mail;
- dispositivo;
- identidade;
- variáveis temporais;
- classe alvo `isFraud`.

---

## Pipeline de dados

1. Validação dos arquivos de origem.
2. Conversão de CSV para Parquet.
3. Junção das bases transacional e de identidade.
4. Auditoria de tipos, cardinalidade e valores ausentes.
5. Análise exploratória.
6. Engenharia de atributos.
7. Divisão temporal entre treino, validação e teste.
8. Treinamento de modelos baseline.
9. Avaliação de thresholds.
10. Análise de impacto financeiro.
11. Exportação dos dados para Power BI.
12. Construção da camada executiva e investigativa.

---

## Arquitetura do projeto

```text
SentinelPay/
├── data/
│   ├── raw/
│   ├── interim/
│   ├── processed/
│   └── external/
├── docs/
│   └── images/
├── notebooks/
│   └── sentinelpay_end_to_end.ipynb
├── powerbi/
│   └── exports/
├── reports/
│   └── audits/
├── scripts/
├── src/
│   └── sentinelpay/
├── tests/
├── README.md
├── requirements.txt
└── pytest.ini
```

---

## Tecnologias utilizadas

### Dados e modelagem

- Python
- Pandas
- NumPy
- PyArrow
- DuckDB
- Scikit-learn
- LightGBM

### Visualização

- Power BI
- DAX
- Matplotlib
- Jupyter Notebook

### Engenharia e qualidade

- Pytest
- Ruff
- Git
- GitHub

---

## Métricas de avaliação

Como a classe de fraude é desbalanceada, acurácia isolada não é suficiente.

As principais métricas consideradas são:

- Precision;
- Recall;
- F1-Score;
- ROC-AUC;
- PR-AUC;
- matriz de confusão;
- custo de falso positivo;
- custo de falso negativo;
- valor financeiro recuperado;
- volume encaminhado para revisão manual.

---

## Como executar

### Criar o ambiente virtual

```bash
python -m venv .venv
```

### Ativar o ambiente

Windows:

```bash
.venv\Scripts\activate
```

Linux ou macOS:

```bash
source .venv/bin/activate
```

### Instalar as dependências

```bash
pip install -r requirements.txt
```

### Preparar os dados

```bash
python scripts/bootstrap_data.py
python scripts/prepare_local_data.py
```

### Executar os testes

```bash
pytest
```

### Abrir o notebook principal

```bash
jupyter notebook notebooks/sentinelpay_end_to_end.ipynb
```

---

## Limitações

- Os produtos são anonimizados.
- A base não contém todo o contexto operacional.
- Associação estatística não representa causalidade.
- Algumas categorias possuem baixo volume.
- Médias podem ser influenciadas por outliers.
- Padrões históricos podem mudar ao longo do tempo.

---

## Próximas etapas

- aprofundar cruzamentos multivariados;
- validar clusters de risco;
- comparar modelos supervisionados;
- otimizar threshold por custo financeiro;
- aplicar técnicas de interpretabilidade;
- criar API de scoring;
- realizar deploy;
- monitorar drift e performance.

---

## Conclusão

O SentinelPay foi desenvolvido como uma solução de análise antifraude orientada a negócio.

O projeto conecta:

- entendimento do problema;
- análise exploratória;
- mensuração de impacto financeiro;
- visualização executiva;
- investigação operacional;
- preparação para modelagem preditiva.

O Produto C apresentou a maior severidade financeira. Visa e Mastercard concentraram o maior volume absoluto de fraudes, enquanto a Discover apresentou o maior risco proporcional.

A proposta final é transformar padrões históricos em critérios de decisão capazes de apoiar autenticação, revisão, bloqueio e gestão de risco.

---

## Autor

**Mateus de Oliveira Souto**

[LinkedIn](https://www.linkedin.com/in/mateussouto01/) • [GitHub](https://github.com/MateusSouto01)
