# Deal or No Deal - Futebol

Jogo de montar um time de futebol escolhendo maletas, em versões de 5 ou 11 posições.

## Testar a versão Flask (recomendada)

O arquivo `render.yaml` configura o deploy do aplicativo Flask no Render. Para publicar:

1. Entre no [Render](https://render.com/) e escolha **New → Blueprint**.
2. Conecte sua conta GitHub, selecione este repositório e confirme a criação do serviço detectado pelo `render.yaml`.
3. Abra a URL fornecida pelo Render. Essa é a versão que executa `app.py`, usa os templates Flask e recebe as alterações de Python enviadas para `master`.

O Render instala as dependências de `requirements.txt` e gera automaticamente a chave secreta usada pelas sessões. No plano gratuito, o serviço pode dormir quando não é usado; a primeira abertura depois disso pode demorar um pouco.

## GitHub Pages

O workflow em `.github/workflows/pages.yml` continua publicando a versão estática do navegador quando há um push para `master`. Ela não executa `app.py` nem os templates Flask; use a URL do Render para testar essas alterações. A versão estática continua disponível em **Settings → Pages**.
