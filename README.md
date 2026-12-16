# Rumavi

Site e painel do Rumavi. Rumo certo, vida inteira.

- `src/`: as telas, uma por arquivo (`Main` é o site, `Painel` e as áreas são o app).
- `runtime.js`: o motor que faz as telas funcionarem no navegador.
- `static/`: ícone, manifesto do app e cabeçalhos.
- `build.py`: gera a pasta `dist/` com as rotas `/`, `/painel`, `/trabalho`, `/financas`, `/estudo`, `/saude`, `/casa`, `/habitos` e `/metodo`.

## Publicação

Cada push na branch `main` gera o site e publica no Cloudflare Pages (projeto `rumavi`).
O repositório precisa do segredo `CLOUDFLARE_API_TOKEN` com a permissão Cloudflare Pages: Edit.

Para ver no computador: `python3 build.py src && python3 -m http.server -d dist 8000`.
