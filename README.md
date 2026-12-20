# ProjectTrack API

**Autor:** Gabriel Pinheiro Silveira

**Disciplina:** Desenvolvimento Full Stack Básico da PUC-Rio

O ProjectTrack surgiu da experiência profissional do autor com gerenciamento de projetos e da necessidade de acompanhar prazos e definir prioridades no dia a dia.

API de uso local e individual para organizar projetos, identificar atrasos e selecionar prioridades. Desenvolvida com Python 3.12, Flask, Flask-RESTX, Flask-CORS e SQLite.

## Instalação no Windows

Instale o Git e o Python 3.12 com pip. Confira a versão com `python --version`. A API pode ser executada sozinha.

No PowerShell, abra a pasta onde deseja guardar os projetos. Execute apenas o comando de clonagem de cada repositório que ainda não tiver baixado.

```powershell
git clone https://github.com/bielsilveira/projecttrack-api.git
git clone https://github.com/bielsilveira/projecttrack-front.git
```

Mantenha `projecttrack-api` e `projecttrack-front` lado a lado na mesma pasta para executar o teste integrado.

Crie o ambiente virtual dentro de `projecttrack-api` e instale as dependências da API.

```powershell
Set-Location .\projecttrack-api
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

## Execução

Sempre que quiser iniciar a API, abra o PowerShell em `projecttrack-api` e execute o comando abaixo. O caminho aponta diretamente para o Python do ambiente virtual, dispensando a ativação manual.

```powershell
.\.venv\Scripts\python.exe app.py
```

Mantenha o terminal aberto. Acesse o [Swagger UI](http://127.0.0.1:5000/docs/) para verificar a API. Para usar a interface, abra `projecttrack-front/index.html` diretamente no navegador. Encerre a API com Ctrl+C.

O SQLite cria `projects.db` ao lado de `app.py` e preserva os dados entre execuções. O Git ignora esse arquivo.

## Contrato

Abra [Swagger UI](http://127.0.0.1:5000/docs/) ou o [JSON Swagger](http://127.0.0.1:5000/swagger.json). Use Try it out e Execute no POST. Copie o id retornado para as operações individuais. Execute DELETE por último.

| Método | Caminho | Resultado |
|---|---|---|
| POST | /projects/ | 201 com projeto e id |
| GET | /projects/ | 200 com lista por prazo |
| GET | /projects/{id} | 200 com projeto |
| PUT | /projects/{id} | 200 com projeto atualizado |
| DELETE | /projects/{id} | 204 sem corpo |
| GET | /projects/summary | 200 com total, done e late |
| GET | /projects/focus | 200 com até três pendências por prioridade, prazo e id |

Envie os quatro campos em JSON no POST e PUT.

```json
{"title":"Entrega do MVP","deadline":"2027-05-10","priority":"Alta","status":"Planejado"}
```

O título aceita 1 a 100 caracteres com conteúdo. Use uma data válida AAAA-MM-DD, prioridade Alta, Média ou Baixa e situação Planejado, Em andamento ou Concluído. O resumo considera atrasadas as pendências anteriores ao dia local do servidor. Dados inválidos retornam 400 e um id inexistente retorna 404.

## Testes automatizados

Execute os comandos em `projecttrack-api` após a instalação. Os testes usam bancos temporários.

### Testes unitários

O módulo `unittest` já acompanha o Python. O arquivo `test_app.py` verifica validação, persistência, respostas de erro, resumo e ordenação.

```powershell
.\.venv\Scripts\python.exe -m unittest -v
```

### Teste integrado no navegador

Instale o Microsoft Edge e mantenha `projecttrack-front/index.html` na estrutura indicada acima. Pare a API com Ctrl+C para liberar a porta 5000. Instale o Playwright no mesmo ambiente virtual uma única vez.

```powershell
.\.venv\Scripts\python.exe -m pip install playwright==1.66.1
```

Execute o teste com o comando abaixo.

```powershell
.\.venv\Scripts\python.exe browser_test.py
```

O script inicia a API temporariamente, executa as sete operações no Swagger e abre o `index.html` via `file://` no Edge em segundo plano. Verifica as requisições da interface e os resultados das ações. Uma execução bem-sucedida termina sem erros e exibe as respostas HTTP no terminal.

## Limites

Servidor de desenvolvimento sem autenticação. O CORS aceita origem null para arquivos locais, compartilhada por outros contextos do navegador. Use dados de demonstração, mantenha a API em loopback e encerre após o uso.

