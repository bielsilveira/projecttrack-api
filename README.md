# ProjectTrack API

API de uso local e individual para organizar projetos, identificar atrasos e selecionar prioridades. Desenvolvida com Python 3.12, Flask, Flask-RESTX, Flask-CORS e SQLite.

## Execução no Windows

Abra o PowerShell na pasta deste repositório com Python 3.12 instalado.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

No workspace preparado, basta executar `..\.venv\Scripts\python.exe app.py`. Deixe o terminal aberto. Encerre com Ctrl+C. A aplicação cria projects.db ao lado de app.py e mantém os dados entre execuções. O Git ignora esse arquivo.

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

## Verificação

Com o servidor parado e os repositórios irmãos chamados backend e frontend, execute na pasta backend. Os testes usam bancos temporários. O teste de navegador exige Edge instalado e porta 5000 livre.

```powershell
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe -m pip install playwright==1.66.1
.\.venv\Scripts\python.exe browser_test.py
```

No ambiente compartilhado preparado, substitua o prefixo `.\.venv` por `..\.venv`. test_app.py cobre validação, persistência, erros, resumo e ordenação. browser_test.py usa os controles do Swagger e do frontend aberto por arquivo.

## Limites

Servidor de desenvolvimento sem autenticação. O CORS aceita origem null para arquivos locais, compartilhada por outros contextos do navegador. Use dados de demonstração, mantenha a API em loopback e encerre após o uso.

