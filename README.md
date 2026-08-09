# HMAC API Simulator

Pequeno projeto em Python e HTML para simular a geração de um JWT baseado em HMAC-SHA256, com uma interface simples e visual de portfólio.

## O que é

Este projeto permite preencher dados de uma requisição API (API key, método, endpoint, secret e body) e gerar um token JWT de forma visual e didática.

## Funcionalidades

- Interface simples em HTML/CSS
- Geração de JWT no backend com Python
- Fallback para geração local no navegador quando o endpoint do backend não está disponível
- Estrutura organizada com arquivos separados para HTML, CSS e Python

## Estrutura do projeto

- `index.html` — página principal da interface
- `styles.css` — estilos da aplicação
- `hmac_simulator.py` — servidor Python que serve a página e expõe o endpoint de geração

## Como executar

### Opção 1: usando o servidor Python customizado

```bash
python3 hmac_simulator.py
```

Depois abra no navegador:

```text
http://127.0.0.1:8000/
```

### Opção 2: usando o servidor estático do Python

```bash
python3 -m http.server 8005
```

Depois abra:

```text
http://127.0.0.1:8005/
```

## Como usar

1. Preencha os campos da seção "API Request".
2. Clique em "Generate HMAC Signature".
3. O resultado será mostrado na seção "Signature".

## Observações

- O projeto é uma demonstração simples para fins de estudo e portfólio.
- O JWT gerado é um exemplo didático e não substitui uma implementação real de autenticação em produção.

## Autor

Daniel Muniz
