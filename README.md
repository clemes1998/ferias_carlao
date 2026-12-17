# Férias do Carlão

Contagem regressiva das férias do Carlão, com um botão que manda mensagem no WhatsApp dele.

- Saída: 18/12/2026 às 17h (Brasília)
- Volta: 05/01/2027 às 8h (Brasília)

## Rodar localmente

A página usa ES modules, então precisa de um servidor (não abre via `file://`):

```
python3 -m http.server 8765
```

Abra `http://localhost:8765`. Para simular outro momento: `http://localhost:8765/?agora=2026-12-25T10:00` (sem fuso = horário de Brasília).

Testes da lógica: `npm test` (Node 22+, sem dependências).

## Publicação

GitHub Pages, branch `main`, pasta raiz (`/`). O arquivo `.nojekyll` desliga o processamento Jekyll.

## Segurança

Este repositório é público. Não commite chaves, tokens ou arquivos `.env` — o `.gitignore` bloqueia os padrões mais comuns, mas confira o `git status` antes de cada commit.
