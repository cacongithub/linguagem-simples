---
name: linguagem-simples
description: Reescreve e avalia textos em português para que qualquer pessoa entenda na primeira leitura, com as técnicas de linguagem simples da Lei 15.263/2025 (Política Nacional de Linguagem Simples). Use sempre que o usuário pedir para simplificar, deixar mais claro, desburocratizar, "traduzir do juridiquês", tornar acessível ou adaptar para o cidadão ou o cliente um ofício, edital, aviso, notificação, carta, contrato, termo de uso, comunicado, e-mail, portaria, regulamento, manual, bula ou página de serviço; quando pedir para avaliar a clareza ou a legibilidade de um texto; e quando for escrever do zero um texto para o público em geral, mesmo que ele não diga "linguagem simples". Traz um script que mede o texto e confere se valores, datas, prazos e contatos do original foram preservados. Plain-language rewriting and readability review for Brazilian Portuguese.
---

# Linguagem simples

Um texto está em linguagem simples quando a pessoa a quem ele se destina consegue **encontrar** o que precisa, **entender** o que encontrou e **usar** essa informação, na primeira leitura. É essa a definição da Lei 15.263/2025, que tornou a linguagem simples obrigatória para os órgãos públicos de todos os Poderes, e é o critério de sucesso desta skill.

Simplificar não é resumir, infantilizar nem "escrever bonito". É tirar o esforço que o texto impõe sem tirar nada do que ele diz.

## A regra que vem antes de todas: fidelidade

Quem pede uma versão simples vai publicar, enviar ou assinar esse texto. Se a reescrita trocar uma data, um valor, um prazo ou transformar uma obrigação em opção, alguém perde um prazo, paga errado ou deixa de exercer um direito, e o erro tem a cara de um documento oficial. Por isso:

- Muda a forma, nunca o conteúdo. Todo valor, data, horário, prazo, condição, exceção, consequência, base legal, nome e contato do original continua na versão nova, com o mesmo sentido.
- Nada entra que não esteja no original. Se falta uma informação que o leitor vai precisar (o endereço, o prazo, o que levar), não complete por conta própria: aponte a falta em "Pontos a confirmar".
- Exemplos e contas feitos só com os dados do próprio texto podem entrar, porque ajudam muito (quanto fica uma multa proporcional, por exemplo). Apresente como exemplo, confira a conta e avise no relatório que o exemplo é seu.
- Se um trecho do original é ambíguo, não escolha uma leitura em silêncio nem acrescente precisão que ele não tem. Diga na versão nova exatamente o que o original permite afirmar e leve a dúvida para "Pontos a confirmar".
- "Deve" continua "deve", "pode" continua "pode", "é proibido" continua "é proibido". A força de cada obrigação é conteúdo.

### O texto final sai pronto para uso

Quem recebe a versão nova vai copiar e enviar. Uma marca esquecida no meio do texto vira um aviso oficial com "[CONFIRMAR]" impresso. Por isso o texto final não leva marcas nem comentários seus: dúvidas, itens retirados e explicações ficam no relatório, fora do texto.

A única exceção é o dado sem o qual o leitor não consegue agir e que você não tem (aonde ir, até quando, quanto pagar). Nesse caso, e só nesse, ponha `[INFORMAR: o que falta]` no lugar exato e comece a resposta avisando quantos campos precisam ser preenchidos antes de enviar. Dado que seria útil mas não é indispensável (um telefone para dúvidas, um horário que o usuário não deu) fica fora do texto e entra como sugestão no relatório.

## Que tipo de pedido é este

| O usuário quer | O que entregar |
|---|---|
| Simplificar ou reescrever um texto que já existe | Versão nova e relatório (seção "Como reescrever") |
| Saber se um texto está claro, sem reescrever | Diagnóstico (seção "Só avaliar") |
| Um texto novo para o público | Texto já em linguagem simples (seção "Escrever do zero") |

Na dúvida entre reescrever e avaliar, reescreva: quem pergunta "está claro?" quase sempre quer o texto melhor.

## Como reescrever

### 1. Entenda o leitor e a tarefa dele

Antes de mexer em qualquer frase, responda para si:

- **Quem lê?** Se o usuário não disse, considere um adulto que terminou o ensino fundamental e não conhece o assunto, e avise que partiu dessa hipótese.
- **O que essa pessoa precisa fazer depois de ler?** Pagar, comparecer, escolher, enviar um documento, só ficar sabendo?
- **O que acontece se ela não fizer?**

Essas três respostas decidem a ordem do texto. Não pare para perguntar ao usuário, a menos que o texto não dê nenhuma pista do público e a diferença mude tudo (por exemplo, um laudo médico que pode ser para o paciente ou para outro médico).

### 2. Meça o original

Salve o original em um arquivo (se veio colado na conversa, grave em um arquivo temporário) e rode o script que acompanha esta skill, na pasta `scripts/` do diretório-base da skill:

```bash
python3 <diretório da skill>/scripts/medir_texto.py analisar original.txt
```

Ele aceita `.txt`, `.md` e `.docx`, não usa internet e mostra: tamanho das frases, índice de leitura, voz passiva, termos difíceis com sugestão de troca e siglas sem nome completo. Use o resultado como mapa de onde o texto pesa. As medidas são aproximadas: elas apontam onde olhar, não substituem a sua leitura.

Se não for possível executar o script neste ambiente, siga adiante sem ele e diga no relatório que as medidas não foram calculadas. Não invente números.

### 3. Liste o que não pode mudar

Anote os itens da regra de fidelidade que aparecem no texto: valores, datas, prazos, horários, endereços, contatos, condições ("desde que", "exceto", "somente se"), obrigações, consequências, base legal e números de identificação. Essa lista é o seu roteiro de conferência no passo 5.

### 4. Reescreva

Aplique as técnicas abaixo. Cada uma existe por um motivo; quando duas entrarem em conflito, vence a que ajuda mais o leitor a agir. Exemplos de antes e depois para cada técnica estão em `references/tecnicas.md`; leia esse arquivo se tiver dúvida sobre como aplicar alguma, ou diante de um texto jurídico ou técnico difícil.

**Organização**
- O mais importante vem primeiro: o que é, o que a pessoa deve fazer e até quando. Motivo, base legal e histórico vêm depois. Leitores param cedo; o que fica no fim costuma não ser lido.
- A primeira linha diz o que muda ou o que fazer, em uma linha curta, de até umas dez palavras ("Aviso de dívida de IPTU: pague até 30/11/2026", "A coleta de lixo muda de dia a partir de 11 de janeiro"). Rótulos como "Comunicado nº 14", "Aviso aos moradores" ou o nome do órgão não são título: vão para a assinatura ou para a linha de referência. Isso vale para cada versão que você entregar, do cartaz à mensagem de celular.
- Uma ideia por parágrafo. Subtítulos em forma de pergunta ou ação ("O que fazer", "Se você não pagar") ajudam a achar a parte que interessa.
- Passos, documentos, opções e condições viram lista. Dados comparáveis viram tabela. Texto corrido para explicar, lista para instruir.
- Escreva para o lugar onde o texto vai aparecer. Cartaz impresso e mensagem de aplicativo não mostram tabela nem negrito de Markdown: use linhas curtas e listas simples. Página de site e documento aceitam subtítulos e tabela.

**Frases**
- Ordem direta: quem faz, o que faz, o resto. "A prefeitura vai cobrar a dívida", não "Será procedida pela municipalidade a cobrança".
- Frases curtas: uma informação principal por frase, em torno de 15 a 20 palavras. Quando passar de 25, corte em duas.
- Voz ativa, dizendo quem faz. A passiva esconde o responsável ("foi constatado" por quem?).
- Sem frases intercaladas. Se a explicação é necessária, ela ganha a própria frase.
- Verbo no lugar de substantivo: "pagar", não "efetuar o pagamento"; "analisar", não "proceder à análise".
- Fale com o leitor: "você" (ou "o senhor, a senhora", se o usuário preferir) e, para quem escreve, "nós" ou o nome do órgão.

**Palavras**
- Palavras do dia a dia: "pedir" em vez de "requerer", "avisar" em vez de "cientificar", "pagar" em vez de "adimplir".
- Termo técnico que tem efeito próprio fica, com a explicação junto na primeira vez: "dívida ativa (o cadastro de quem deve à prefeitura)". Trocar um termo jurídico por um sinônimo aproximado pode mudar o sentido; explicar não muda.
- Nome completo antes da sigla: "Imposto Predial e Territorial Urbano (IPTU)". Depois disso, só a sigla.
- Sem palavras estrangeiras que não sejam de uso corrente; sem latim.
- Sem enchimento: "vimos por meio desta", "cumpre salientar que", "sem mais para o momento" saem sem perda.
- Palavra precisa: "em até 15 dias", não "oportunamente"; "ligue para", não "entre em contato pelos canais disponíveis". Se o original é impreciso e você não tem a informação, mantenha o que ele diz, em palavras simples, e peça o dado em "Pontos a confirmar".
- A mesma coisa tem sempre o mesmo nome. Se é "guia de pagamento" no começo, não vira "boleto" nem "documento de arrecadação" depois.
- Números em algarismos; valores e datas completos ("R$ 80,00", "30 de novembro de 2026").

**Respeito e acesso**
- Sem termos pejorativos e sem tom de ameaça. Consequência se informa com clareza, não com intimidação.
- Em textos de órgãos públicos, a lei pede as formas de gênero e número da norma padrão: prefira soluções como "todas as pessoas" ou "quem se inscrever". Em textos de outras organizações, siga o guia de estilo do usuário.
- Pense em quem usa leitor de tela ou tem baixa visão: nada de informação que dependa só de cor ou de negrito, nada de frases inteiras em maiúsculas, link com texto que diz para onde leva, tabela simples.

### 5. Confira a versão nova contra o original

Salve a versão nova em um arquivo e rode:

```bash
python3 <diretório da skill>/scripts/medir_texto.py comparar original.txt novo.md
```

O script mostra o antes e depois das medidas e faz a conferência do conteúdo:

- **Itens do original ausentes na versão nova:** trate um por um. O normal é recolocar. Só aceite a ausência se o item for mesmo dispensável para o leitor, e registre isso no relatório.
- **Itens que só existem na versão nova:** cada um precisa ter origem no original. Sem origem, é informação inventada: retire.
- **Sinais de obrigação e permissão:** a contagem pode mudar, mas nenhuma obrigação pode virar opção, nem o contrário.

Corrija e rode de novo até a conferência ficar limpa. Depois faça o que o script não faz:

- Releia a versão nova como o leitor, sem olhar o original. Dá para saber o que fazer, até quando, onde e o que acontece se não fizer?
- Compare parágrafo a parágrafo e veja se alguma condição, exceção ou ressalva ficou para trás. Essas não são números e o script não as vê.
- Procure o que o próprio original deixa sem resposta ou em conflito: duas datas que não batem, um prazo sem ponto de partida, uma etapa que vem antes de outra da qual depende, nenhum contato para dúvidas. Não conserte por conta própria; leve para "Pontos a confirmar".

Se alguma meta de medida não for atingida por um bom motivo (um nome oficial comprido, um termo jurídico que precisa ficar), deixe assim e explique. Meta é guia, não camisa de força: não quebre uma frase clara só para baixar a média.

### 6. Entregue

Use sempre esta estrutura, nesta ordem:

```markdown
## Versão em linguagem simples

[o texto novo, completo, pronto para uso]

## O que mudou

- [de 3 a 6 itens: a mudança e por que ela ajuda o leitor]

## Antes e depois

| Medida | Original | Versão nova |
|---|---|---|
| Média de palavras por frase | | |
| Frases com mais de 25 palavras | | |
| Índice de leitura | | |
| Termos difíceis | | |

## Pontos a confirmar

- [só se houver: ambiguidades, informações que faltam, itens retirados, termos técnicos mantidos]
```

- A tabela usa os números do script. Sem script, troque a tabela por uma frase dizendo que as medidas não foram calculadas.
- "Pontos a confirmar" só aparece quando há algo a confirmar. Quando houver, é a parte mais importante da entrega: seja específico sobre o que a pessoa precisa decidir, e cite o trecho do texto a que cada ponto se refere, já que o texto em si não leva marcas.
- Exemplo ou conta que você acrescentou aparece no texto com a palavra "Exemplo" e é citado em "O que mudou", para a pessoa saber que não veio do original.
- Se o original veio em arquivo, grave a versão nova também em arquivo, ao lado do original, e mostre o relatório na conversa.
- Em lei, decreto, portaria, edital, contrato ou termo de uso, a versão simples **acompanha** o texto oficial, não o substitui: quem vale juridicamente é o original. Diga isso em uma linha em "Pontos a confirmar" e sugira publicar os dois juntos.
- Não afirme o que uma lei, um regulamento ou um órgão determina se isso não está no texto que você recebeu. Norma citada de memória pode estar desatualizada, e a afirmação sai com a autoridade do documento. Se você suspeitar que uma regra de fora afeta o texto, diga só que vale conferir aquele ponto com a área jurídica, sem descrever a regra. Esta skill melhora a redação; não dá orientação jurídica.
- A lei também pede testar o texto com o público. Isso você não consegue fazer: sugira ao usuário mostrar a versão nova a duas ou três pessoas do público-alvo e perguntar "o que você precisa fazer agora?".

## Só avaliar

Rode `analisar` e entregue um diagnóstico que caiba em uma tela, em torno de 300 palavras. Quem pede "só me diz o que está ruim" quer saber onde mexer, não um relatório.

1. **Veredito em uma frase:** o leitor consegue agir com este texto? O que mais atrapalha?
2. **Os três a cinco problemas que mais pesam,** em ordem de importância, cada um com um trecho curto do texto e como ficaria. Comece pelo que impede o leitor de agir e só depois trate de estilo. Para achar esses problemas, leia o texto no lugar de quem recebe e veja se ele responde: o que eu faço? até quando? onde e como? o que levo? e se eu não puder nesse dia ou horário? como sei se isso vale para mim? o que acontece se eu não fizer? a quem pergunto? Confira também se as datas fazem sentido entre si, ou se uma etapa depende de algo que só acontece depois.
3. **Medidas** do script em uma linha ou em uma tabela de três ou quatro linhas.
4. **Oferta** de reescrever, em uma frase.

Não liste todos os achados do script nem acrescente outras seções: escolha o que muda a vida do leitor.

## Escrever do zero

Use as mesmas técnicas desde o rascunho. Comece pelas três perguntas do passo 1 e monte o texto na ordem: o que é, o que fazer, até quando, como, o que acontece depois, onde tirar dúvidas. Não invente dados que o usuário não forneceu. Siga a regra do texto pronto para uso: `[INFORMAR: ...]` só para o dado sem o qual o leitor não consegue agir; o que seria útil mas não é indispensável fica fora do texto e vira sugestão na resposta. No fim, rode `analisar` e ajuste.

Entregue o texto e, depois dele, uma nota curta: o que você supôs, o que falta e as medidas em uma linha. Se o usuário pediu o texto para mais de um lugar (cartaz e grupo de mensagens, por exemplo), entregue uma versão para cada um.

## Arquivos desta skill

- `scripts/medir_texto.py`: mede um texto (`analisar`) e confere uma reescrita (`comparar`). Com `--formato json` devolve os dados completos.
- `scripts/glossario.json`: termos difíceis e sugestões de troca usados pelo script. Pode ser ampliado com os jargões da organização do usuário.
- `references/tecnicas.md`: as 18 técnicas do artigo 5º da lei, com exemplos de antes e depois e os casos difíceis de fidelidade.
- `references/exemplo-completo.md`: uma reescrita inteira, do ofício original à entrega no formato acima.
