# HMAC API Simulator

Projeto didático que gera um JWT assinado com HMAC-SHA256 a partir dos dados de uma requisição. A interface é feita em Vue.js e a API em Django.

## Estrutura

```text
HMAC-API-Simulator/
├── .venv/               # ambiente virtual Python local
├── api/
│   ├── config/          # configurações e rotas Django
│   ├── signatures/      # API e geração do JWT
│   └── manage.py
├── app/                 # aplicação Vue.js
├── .gitignore
├── requirements.txt
└── README.md
```

## Como executar

É necessário ter Python 3.10 ou superior, Node.js (20.19+ ou 22.12+) e npm instalados.

Na raiz do projeto, crie o ambiente virtual e instale as dependências Python:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Se o ambiente virtual já existir, apenas ative-o e instale as dependências. Inicie o Django:

```bash
python api/manage.py runserver 127.0.0.1:8005
```

Em outro terminal, na raiz do projeto, instale e inicie o Vue:

```bash
cd app
npm install
npm run dev
```

Abra **http://127.0.0.1:5174/**. O Vite encaminha as chamadas `/api` para o Django na porta 8005; mantenha os dois servidores em execução. Para parar cada servidor, pressione `Ctrl+C` no terminal correspondente.

Se a porta do Django estiver ocupada, escolha outra ao iniciar o servidor e atualize o destino do proxy em `app/vite.config.js`. Se a porta 5174 do Vue estiver ocupada, use `npm run dev -- --port 5175` dentro de `app` e acesse **http://127.0.0.1:5175/**. O Django permite essas duas portas locais; para usar outra porta do Vue, adicione a origem correspondente em `CSRF_TRUSTED_ORIGINS` em `api/config/settings.py`.

## Como usar

Na página inicial, selecione **HMAC-SHA256** no menu lateral. Preencha os campos de API key, método, endpoint, secret e body e clique em **Generate HMAC Signature**. O JWT aparecerá na seção **Signature**. O projeto não envia uma requisição ao endpoint informado.

Na opção **API Key**, simule o envio por header personalizado, query string ou Bearer Token e copie a representação gerada. Essa simulação acontece somente no navegador e não envia a chave ou uma requisição ao endpoint. Evite usar chaves reais: elas ficam visíveis no resultado e podem ser copiadas para a área de transferência.

Para executar os testes da API:

```bash
python api/manage.py test signatures
```

Para executar os testes do simulador de API Key:

```bash
cd app
npm test
```

## Observações

- Este projeto é uma demonstração para estudo e não deve ser usado em produção ou com credenciais reais.
- O Django precisa estar em execução para gerar o JWT. Não há geração alternativa no navegador.
- As configurações Django e o proxy Vite são destinados ao desenvolvimento local.
