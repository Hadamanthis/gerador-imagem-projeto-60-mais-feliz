# 🎂 Projeto 60 + Feliz — Gerador de Aniversariantes

Gera automaticamente imagens dos aniversariantes do mês para exibição no Projeto 60 + Feliz.  
Lê os dados diretamente do Google Sheets, filtra pelo mês configurado e produz imagens prontas para uso.

---

## Como funciona

1. Lê a lista de alunos de uma planilha no Google Sheets
2. Filtra os aniversariantes do mês configurado
3. Gera uma imagem por grupo de até 10 nomes, com layout dinâmico sobre a imagem de fundo

---

## Preview

**Imagem gerada:**

![Exemplo de imagem gerada](assets/preview_imagem.png)

**Terminal:**

![Exemplo do terminal](assets/preview_terminal.png)

## Estrutura do projeto

```
📁 projeto/
    main.py               # código principal
    config.env            # configurações (turma, mês, IDs das planilhas)
    credenciais.json      # chave de acesso ao Google Sheets (não versionar!)
    background.jpg        # imagem de fundo festiva
    manual_projeto60feliz.pdf  # manual de configuração para usuários finais
```

---

## Pré-requisitos

- Python 3.11+
- Conta Google com acesso ao Google Cloud Console
- Planilha no Google Sheets com colunas `nome` e `nascimento` (formato `DD/MM/AAAA`)

---

## Instalação

```bash
pip install pillow gspread google-auth python-dotenv
```

---

## Configuração

Renomeia o arquivo 'config_test.env' para 'config.env' e edite as seguintes informações:

```env
TURMA=segunda                        # segunda ou quarta
MES_ALVO=                            # vazio = mês atual | número 1-12 para forçar
NOMES_POR_PAGINA=10
CAMINHO_FUNDO=background.jpg
GOOGLE_SHEET_ABA=Alunos
GOOGLE_SHEET_ID_SEGUNDA=seu_id_aqui
GOOGLE_SHEET_ID_QUARTA=seu_id_aqui
```

Para configurar o acesso ao Google Sheets (conta de serviço, credenciais JSON e compartilhamento da planilha), consulte o **manual_projeto60feliz.pdf**.

---

## Uso

```bash
python main.py
```

O programa exibe um resumo das configurações e aguarda confirmação antes de gerar as imagens.  
Os arquivos gerados aparecem na raiz do projeto como `aniversariantes_pagina_1.png`, `aniversariantes_pagina_2.png`, etc.

---

## Gerando o executável

Para distribuir sem necessidade de Python instalado:

```bash
pip install pyinstaller
pyinstaller --onefile --name projeto60feliz main.py
```

O executável ficará em `dist/projeto60feliz.exe`. Distribua junto com:
- `config.env`
- `credenciais.json`
- `background.jpg`

---

## Roadmap

- [ ] Integração com LangGraph para orquestração do fluxo
- [ ] Geração de mensagem de parabéns via LLM (Groq)
- [ ] Geração de imagem de fundo via fal.ai
- [ ] Interface gráfica para configuração
- [ ] Suporte a mais turmas via config.env

---

## Licença

Uso interno — Projeto 60 + Feliz.