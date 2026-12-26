# Linguagem Simples

Plugin para o Claude que reescreve e avalia textos em português para que qualquer pessoa entenda na primeira leitura. Segue as técnicas do artigo 5º da Lei 15.263/2025, que criou a Política Nacional de Linguagem Simples para os órgãos públicos de todos os Poderes.

*English summary below.*

## O que faz

- **Reescreve** ofícios, editais, avisos, notificações, cartas, contratos, termos de uso, comunicados e e-mails em linguagem simples.
- **Avalia** a clareza de um texto e aponta o que mais atrapalha o leitor.
- **Escreve do zero** textos para o público em geral.
- **Confere a fidelidade:** compara a versão nova com o original e avisa se algum valor, data, horário, prazo, número, e-mail ou link ficou de fora, ou se apareceu um dado que não estava no original.

Toda reescrita vem com um relatório: o que mudou e por quê, as medidas de antes e depois e os pontos que uma pessoa precisa confirmar.

## Como usar

Depois de instalar o plugin, peça em português comum. Por exemplo:

- "Simplifique este ofício para o cidadão entender."
- "Este aviso de cobrança está claro? O que você mudaria?"
- "Escreva um comunicado aos moradores sobre a troca do dia da coleta de lixo."

## O que o plugin executa

O plugin tem uma skill (`skills/linguagem-simples`) e um script em Python, `scripts/medir_texto.py`, que a skill usa para medir os textos.

- O script lê somente os arquivos de texto que recebe como argumento (`.txt`, `.md` ou `.docx`) e o arquivo `glossario.json`, que fica na mesma pasta.
- Ele escreve o resultado na saída padrão. Não grava, não apaga e não altera arquivos.
- Não acessa a internet, não envia dados a lugar nenhum e não instala nada.
- Usa apenas a biblioteca padrão do Python 3.9 ou mais recente. Não tem dependências.
- O plugin não tem hooks, servidores MCP nem comandos que rodem sozinhos.

Você também pode usar o script diretamente:

```bash
python3 skills/linguagem-simples/scripts/medir_texto.py analisar oficio.txt
```

```bash
python3 skills/linguagem-simples/scripts/medir_texto.py comparar oficio.txt oficio-simples.md
```

Acrescente `--formato json` para receber os dados completos.

## O que o script mede

| Medida | Meta |
|---|---|
| Média de palavras por frase | até 20 |
| Frases com mais de 25 palavras | nenhuma |
| Parágrafos com mais de 100 palavras | nenhum |
| Índice de leitura (Flesch adaptado ao português) | 50 ou mais |
| Jargão, juridiquês, estrangeirismo e frases de enchimento | nenhum |
| Siglas pouco conhecidas sem nome completo | nenhuma |
| Voz passiva | até 10% das frases |

O glossário de termos difíceis está em `scripts/glossario.json` e pode ser ampliado com os jargões da sua organização.

## Limites

- As medidas são aproximações feitas com regras simples. Elas apontam onde olhar; não dão nota final.
- A conferência automática cobre números, valores, datas, horários, e-mails e links. Condições e exceções escritas em palavras dependem de leitura humana.
- A versão simples de uma lei, edital ou contrato acompanha o texto oficial e não o substitui.
- A lei pede testar o texto com o público. Isso continua sendo trabalho de pessoas.
- O plugin não dá orientação jurídica.

## Testes

```bash
python3 -m unittest discover -s tests
```

Os casos de avaliação da skill estão em `skills/linguagem-simples/evals/`.

## Licença

MIT. Veja o arquivo `LICENSE`.

---

## English summary

A Claude plugin that rewrites and reviews Brazilian Portuguese texts in plain language, following the writing techniques listed in Article 5 of Brazilian Federal Law 15.263/2025 (National Plain Language Policy).

It bundles one skill and one Python script. The script measures sentence length, readability, passive voice, jargon and unexplained acronyms, and checks that every amount, date, time, number, e-mail address and link from the original text is still present in the rewrite. It only reads the text files passed to it, prints its result, makes no network requests, writes no files and has no dependencies beyond the Python standard library. The plugin ships no hooks and no MCP servers.
