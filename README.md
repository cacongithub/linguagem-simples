# Linguagem Simples

Plugin para o Claude que reescreve e avalia textos em português para que qualquer pessoa entenda na primeira leitura. Segue as técnicas do artigo 5º da Lei 15.263/2025, que criou a Política Nacional de Linguagem Simples para os órgãos públicos de todos os Poderes.

*English summary below.*

## O que faz

- **Reescreve** ofícios, editais, avisos, notificações, cartas, contratos, termos de uso, comunicados e e-mails em linguagem simples.
- **Avalia** a clareza de um texto e aponta o que mais atrapalha o leitor.
- **Escreve do zero** textos para o público em geral.
- **Confere a fidelidade:** segue um roteiro de conferência, item por item, para que nenhum valor, data, horário, prazo, número, e-mail ou link do original fique de fora, e para que não apareça dado que não estava no original.

Toda reescrita vem com um relatório: o que mudou e por quê, as medidas de antes e depois e os pontos que uma pessoa precisa confirmar.

## Como usar

Depois de instalar o plugin, peça em português comum. Por exemplo:

- "Simplifique este ofício para o cidadão entender."
- "Este aviso de cobrança está claro? O que você mudaria?"
- "Escreva um comunicado aos moradores sobre a troca do dia da coleta de lixo."

## O que o plugin executa

Nada. O plugin é feito só de instruções em texto: uma skill (`skills/linguagem-simples`) com quatro arquivos de referência.

- Não tem scripts, programas, hooks, servidores MCP nem comandos.
- Não acessa a internet, não envia dados a lugar nenhum e não instala nada.
- Não lê nem grava arquivos por conta própria. Quem lê o texto que você fornece e escreve a versão nova é o Claude, na sua sessão.

Para contar palavras e frases com exatidão, a skill orienta o Claude a usar a ferramenta de execução de código da sua sessão, se houver uma. Sem essa ferramenta, a contagem é feita frase por frase, e o relatório diz como foi feita.

## O que a skill mede

| Medida | Meta |
|---|---|
| Média de palavras por frase | até 20 |
| Frases com mais de 25 palavras | nenhuma |
| Parágrafos com mais de 100 palavras | nenhum |
| Jargão, juridiquês, estrangeirismo e frases de enchimento | nenhum |
| Siglas pouco conhecidas sem nome completo | nenhuma |

No relatório, só viram número as medidas que duas pessoas contando separadas chegam ao mesmo resultado: a média de palavras por frase, as frases longas e o tamanho da maior frase. Os termos difíceis aparecem pelo nome, em lista. A skill não informa índices de leitura calculados por fórmula.

O glossário de termos difíceis está em `skills/linguagem-simples/references/glossario.md` e pode ser ampliado com os jargões da sua organização.

## Limites

- As medidas são aproximações. Elas apontam onde olhar; não dão nota final.
- A conferência de fidelidade é feita pelo Claude seguindo um roteiro, não por um programa. Ela reduz muito o risco de erro, mas não o elimina: revise a versão nova antes de publicar, sobretudo valores, datas, prazos, condições e exceções.
- A versão simples de uma lei, edital ou contrato acompanha o texto oficial e não o substitui.
- A lei pede testar o texto com o público. Isso continua sendo trabalho de pessoas.
- O plugin não dá orientação jurídica.

## Testes

Os casos de avaliação da skill estão na pasta `evals/`: quatro tarefas (reescrever uma notificação de corte de água, simplificar uma cláusula de contrato, avaliar um comunicado escolar e escrever um aviso do zero), cada uma com os critérios de correção.

## Licença

MIT. Veja o arquivo `LICENSE`.

---

## English summary

A Claude plugin that rewrites and reviews Brazilian Portuguese texts in plain language, following the writing techniques listed in Article 5 of Brazilian Federal Law 15.263/2025 (National Plain Language Policy).

It contains one skill and its reference files, all plain text: the writing techniques, a glossary of hard terms with plainer alternatives, readability targets, and a step-by-step fidelity checklist that makes Claude confirm every amount, date, time, number, e-mail address and link from the original text is still present in the rewrite, and that nothing was added. The plugin ships no scripts, hooks, commands or MCP servers, makes no network requests and installs nothing.
