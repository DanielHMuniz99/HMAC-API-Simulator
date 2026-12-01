# HMAC API Simulator

Projeto didático de segurança para APIs, com interface em Vue.js e backend em Django. Além de simular assinaturas HMAC e autenticação por API Key, permite verificar se uma senha aparece em vazamentos conhecidos.

## Destaque: verificar senhas vazadas

A tela **Verificar senha vazada** consulta a base gratuita [Pwned Passwords](https://haveibeenpwned.com/API/v3#PwnedPasswords) sem enviar a senha em texto:

1. O navegador calcula o hash SHA-1 da senha e envia ao Django somente os cinco primeiros caracteres.
2. O Django consulta o serviço usando esse prefixo, e o navegador compara os sufixos recebidos com o restante do hash.
3. A tela informa se a senha foi encontrada e quantas vezes aparece na base, ou avisa que ela não foi encontrada.

A senha e o hash completo não são enviados nem armazenados pela aplicação; o campo é limpo ao iniciar a consulta. O serviço externo recebe o prefixo e metadados da conexão. Uma senha não encontrada ainda pode ser insegura ou ter sido exposta em outro vazamento. SHA-1 é usado apenas para essa consulta, não para armazenar senhas.

Para proteger o serviço, há um limite **global de uma consulta por segundo**, compartilhado pelos usuários e processos Django que usam o mesmo arquivo local de controle. Consultas acima do limite recebem HTTP 429; a tela pede que o usuário aguarde e tente novamente. O arquivo SQLite guarda apenas o horário da última consulta, não senhas ou hashes. Em múltiplos servidores com arquivos locais separados, o limite não é global entre eles; esse cenário exige um mecanismo de controle compartilhado.

## Estrutura

```text
HMAC-API-Simulator/
├── .venv/               # ambiente virtual Python local
├── api/
│   ├── config/          # configurações e rotas Django
│   ├── passwords/       # consulta à base de senhas vazadas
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

Na opção **Verificar senha vazada**, informe uma senha e clique em **Verificar senha**. A consulta acontece apenas ao clicar no botão.

Para executar os testes da API:

```bash
python api/manage.py test
```

Para executar os testes do frontend:

```bash
cd app
npm test
```

## Observações

- Este projeto é uma demonstração para estudo e não deve ser usado em produção ou com credenciais reais.
- O Django precisa estar em execução para gerar o JWT. Não há geração alternativa no navegador.
- A verificação de senhas exige o Django, acesso à internet e um navegador em contexto seguro, como `localhost` ou HTTPS.
- As configurações Django e o proxy Vite são destinados ao desenvolvimento local.
