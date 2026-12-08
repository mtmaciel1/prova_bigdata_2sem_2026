# Relatório de Uso de IA

Aluno: Matheus de Paula
RA: 6325065

---

## Entrada 1

- **Data:** 07/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), modelo Claude Opus 5.5
- **Etapa:** Leitura do enunciado e planejamento
- **Pergunta literal:**
  "vamos fazer a prova do segundo bimestre agora, do mesmo jeito que fizemos a ultima. Vou te mandar o readme e me diga o que fazer e eu faco a parte exigida pelo professor para nao me perder"
- **Resumo da resposta:** A IA organizou o trabalho em 8 fases (setup, planejamento,
  Dockerfile/run.sh, estágios do mais fácil ao mais difícil, Terraform local,
  execução na AWS, documentação e entrega). Também alertou sobre o problema de
  quebra de linha CRLF no Windows, que poderia quebrar o run.sh dentro do container Linux.
- **O que aproveitei:** A ordem das fases, a priorização dos estágios mais fáceis
  e o clone com `core.autocrlf=input`.
- **O que descartei:** O uso do WSL para comandos Git; usei o Git Bash.
- **Como validei:** Conferi a ordem das fases com os critérios de nota do README
  e verifiquei a configuração com `git config core.autocrlf` (resultado: input).

- **Registro da conversa:**
  - ![Pergunta inicial](ia/2026-12-07_planejamento_01_pergunta.webp)
  - ![Plano em fases](ia/2026-12-07_planejamento_02_fases.webp)
  - ![Alerta sobre CRLF](ia/2026-12-07_planejamento_03_crlf.webp)


---

## Entrada 2

- **Data:** 07/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Planejamento
- **Pergunta literal:** o planejamento seria esse?
- **Resumo da resposta:** A IA orientou como levantar e organizar os dados e informações para compor o planejamento, deixando a estrutura do documento sob minha condução.
- **O que aproveitei:** As orientações sobre como extrair e resumir os dados.
- **O que descartei:** nada
- **Como validei:** Estruturei o planejamento por conta própria e conferi os números com `wc -l`, `grep` e o `gerar_dados.py`.
---

## Entrada 3

- **Data:** 07/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Planejamento
- **Pergunta literal:** Rodei os comandos. O --help deu erro porque o python do Windows não tem pandas, então olhei os valores direto no gerar_dados.py. Resultado:

- events.jsonl: 60 linhas (40 view, 14 add_to_cart, 6 purchase). Campos: event_id, user_id, product_id, event_type, price, ts
- reviews.jsonl: 15 linhas. Campos: review_id, product_id, rating, text
- titles.txt: 10 linhas
- products.json: 10 produtos. Campos: product_id, category, brand, price, title
- features.parquet: event_id, price, price_ratio, event_type_idx, user_bucket, converteu
- escala: 5.000.000 eventos (--volume), 50 usuários, 1 evento por minuto a partir de 01/01/2024

Me ajuda a montar o docs/planejamento.md com as 7 seções? Quero tudo informal e o mais resumido possível. E me diz o que é obrigatório pelo README pra eu não perder ponto.
- **Resumo da resposta:** Se recusou a escrever o documento. Passou o que o README exige e um teste rápido por seção. Avisou que não ia validar a contagem por event_type porque é resultado esperado de um estágio.
- **O que aproveitei:** O roteiro e os testes por seção.
- **O que descartei:** A contagem por event_type que eu tinha colocado no planejamento.
- **Como validei:** Passei cada seção pelo teste que ele deu.

---

## Entrada 4

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Planejamento (revisão)
- **Pergunta literal:** "eu atualizei o planejamento, pode conferir para mim e me dizer o que deve ser ajustado ou onde devo prosseguir?"
- **Resumo da resposta:** Validou os volumes da escala e o desenho inicial, mas apontou erro na confusão entre ML (`DecisionTreeClassifier`) e sentimento (`nlp`), além de tabela de cronograma quebrada e ausência de `wordcount`, `nosql` e detalhes na arquitetura.
- **O que aproveitei:** Corrigi a linha do `scikit-learn` (prevendo `converteu` com `price`, `price_ratio` e `user_bucket`), separei o cálculo de sentimento por léxico (`nlp`), adicionei `wordcount` (MapReduce) e `nosql` (documento), completei o cronograma com 3 colunas e horas e detalhei o fluxo na arquitetura.
- **O que descartei:** Nada.
- **Como validei:** Reli as seções `ml`, `nlp`, `wordcount`, `nosql`, `api` e `aws-lab/job/` no `README.md` e conferi o preview da tabela no VS Code.
- **Registro da conversa:**
  ![Revisão do planejamento sobre ML, NLP e cronograma](ia/2026-12-08_planejamento_05_revisao_tutor.webp)

## Entrada 5

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Planejamento (revisão do desenho)
- **Pergunta literal:** "atualizei o desenho de arquitetura, confira por favor"
- **Resumo da resposta:** Confirmou que o desenho de arquitetura estava completo, com os 4 formatos (`JSONL, JSON, Parquet, TXT`) na caixa `data/amostra`, camadas `raw -> silver -> gold`, áreas LOCAL/AWS, API e `.excalidraw` sincronizado com o `.png`.
- **O que aproveitei:** Mantive o desenho finalizado (`arquitetura.excalidraw` e `arquitetura.png`) e segui para fechar os ajustes finais de texto no `planejamento.md`.
- **O que descartei:** Nada.
- **Como validei:** Conferi visualmente o `.png` exportado e o `.excalidraw` atualizado contra a checklist do `README.md`.
- **Registro da conversa:**
  ![Conferência do desenho de arquitetura atualizado](ia/2026-12-08_planejamento_06_desenho.webp)

## Entrada 6

- **Data:** 08/12/2026
- **Ferramenta e modelo:** Claude (Anthropic), Claude Opus 5.5
- **Etapa:** Planejamento (revisão final)
- **Pergunta literal:** "Atualizei e salvei o planejamento.md com todos os ajustes: ml prevendo converteu, nlp por léxico, cronograma com as 3 colunas e horas, wordcount e nosql na tabela de ferramentas, frase da arquitetura sobre upload, job local e consumo. Pode reler o arquivo e me dizer se já dá pra fazer o commit?"
- **Resumo da resposta:** Confirmou que todos os ajustes exigidos estavam aplicados no `planejamento.md` (incluindo `--volume` pequeno, `terraform destroy` por sessão e `quarentena/` nos riscos) e liberou o commit.
- **O que aproveitei:** Finalizei a revisão do `planejamento.md` e prossegui para atualizar o `USO_DE_IA.md` e preparar o commit.
- **O que descartei:** Nada.
- **Como validei:** Conferi o arquivo `docs/planejamento.md` salvo no preview do VS Code e verifiquei os arquivos alterados antes do commit.
- **Registro da conversa:**
  ![Revisão final do planejamento liberando o commit](ia/2026-12-08_planejamento_07_revisao_final.webp)

## Reflexão final

(a ser escrita ao final da prova)