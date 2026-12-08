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

## Reflexão final

(a ser escrita ao final da prova)