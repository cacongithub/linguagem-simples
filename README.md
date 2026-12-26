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

Com o plugin ativo, peça em português comum. Por exemplo:

- "Simplifique este ofício para o cidadão entender."
- "Este aviso de cobrança está claro? O que você mudaria?"
- "Escreva um comunicado aos moradores sobre a troca do dia da coleta de lixo."

## O que o plugin executa

Nada. O plugin é feito só de instruções em texto: uma skill (`skills/linguagem-simples`) com quatro arquivos de referência.

- Não tem scripts, programas, hooks, servidores MCP nem comandos.
- Não acessa a internet, não envia dados a lugar nenhum e não acrescenta nenhum programa ao computador.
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

## Privacidade

O plugin não coleta, não guarda e não envia nenhum dado. Ele não tem servidor, conector nem código próprio. Os textos que você fornece são lidos pelo Claude na sua própria sessão, sob os termos e a política de privacidade do serviço Claude que você já usa. Nada chega ao autor do plugin.

## Problemas comuns e suporte

- **A skill não foi usada.** Peça de forma explícita: "reescreva em linguagem simples" ou "avalie a clareza deste texto".
- **O relatório veio sem medidas.** Acontece quando o Claude não consegue contar com segurança. Peça "conte as palavras por frase do original e da versão nova".
- **A versão nova mudou ou perdeu um dado.** Diga qual ("o prazo de 30 dias sumiu") e peça para conferir de novo contra o original. Depois, conte o caso em uma issue, para a skill melhorar.
- **O texto ficou informal demais para o seu órgão.** Diga o tratamento que prefere ("use o senhor, a senhora") ou cole um trecho do seu guia de estilo.

Dúvidas, erros e relatos de segurança: abra uma issue em https://github.com/cacongithub/linguagem-simples/issues.

## Testes

Os casos de avaliação da skill estão na pasta `evals/`: quatro tarefas (reescrever uma notificação de corte de água, simplificar uma cláusula de contrato, avaliar um comunicado escolar e escrever um aviso do zero), cada uma com os critérios de correção.

## Licença

MIT. Veja o arquivo `LICENSE`.

---

## English summary

A Claude plugin that rewrites and reviews Brazilian Portuguese texts in plain language, following the writing techniques listed in Article 5 of Brazilian Federal Law 15.263/2025 (National Plain Language Policy).

It contains one skill and its reference files, all plain text: the writing techniques, a glossary of hard terms with plainer alternatives, readability targets, and a step-by-step fidelity checklist that makes Claude confirm every amount, date, time, number, e-mail address and link from the original text is still present in the rewrite, and that nothing was added. The plugin ships no scripts, hooks, commands or MCP servers, makes no network requests and adds no software to the computer.

Privacy: the plugin collects, stores and transmits no data. Support and security reports: https://github.com/cacongithub/linguagem-simples/issues
