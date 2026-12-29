# Deal or No Deal - Futebol

Jogo de montar um time de futebol escolhendo maletas, em versões de 5 ou 11 posições. A versão publicada no GitHub Pages funciona inteiramente no navegador; o andamento da partida fica salvo no armazenamento local do navegador.

## Publicar no GitHub Pages

O workflow em `.github/workflows/pages.yml` publica automaticamente o conteúdo do repositório no GitHub Pages quando há um push para `master`. Também pode ser executado manualmente na aba **Actions**.

Depois que a execução terminar, o endereço do site aparece no resumo do workflow e em **Settings → Pages**. Os arquivos `app.py` e `templates/` permanecem no repositório como a implementação Flask original; o Pages publica a versão estática em `index.html`.
