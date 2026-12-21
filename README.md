# P3R Velvet Fusion Compendium

Aplicação web inspirada na estética de **Persona 3 Reload** para consulta de Personas, receitas de fusão armazenadas, foi utilizado **SQLite** e geração de análise estratégica utilizando **IA generativa como parte do produto** (API do Gemini via back-end em **Python/Flask**).

## Funcionalidades
- Barra de pesquisa em tempo real por nome, Arcana, skill ou afinidade elemental;
- **Página exclusiva para cada Persona** gerada dinamicamente em `/persona?slug=<nome>` (não é necessário criar um arquivo HTML manual para cada uma);
- Banco de dados relacional em **SQLite** (`personas`, `fusions` e `ai_analyses`);
- Pipeline de importação (**ETL**) em `import_personas.py` para carregar todas as Personas de Persona 3 Reload a partir de um arquivo `.tsv`, `.csv` ou `.json` aberto (ex.: [luyluish/persona-compendium](https://github.com/luyluish/persona-compendium) ou [boundlessend/persona3reload_compendium](https://github.com/boundlessend/persona3reload_compendium));
- Integração real com **Gemini API** retornando JSON estruturado (`resumo_estrategico`, `pontos_fortes`, `cuidados`, `build_recomendada`, `dica_fusao`) com cache no SQLite.

## Como rodar localmente

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Edite o arquivo .env e adicione sua GEMINI_API_KEY
python app.py
```
Acesse o `http://localhost:5000`.

## Como importar todas as Personas (ETL)
Baixe o arquivo `.tsv`, `.csv` ou `.json` de um dataset aberto de Persona 3 Reload e em seguida rode:
```bash
python import_personas.py caminho/para/personas.tsv
```

Cada Persona importada ganha automaticamente seu card na busca e uma página própria no  `/persona?slug=<nome>`.
## Esse código foi feito apenas para fins de estudo envolvendo IA para uso generativo de estratégias envolvendo às Personas. Um projeto de um fã do jogo sem nenhum fim lucrativo, podem utilizar o código da forma que quiserem!
