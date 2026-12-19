# Bilheteria segura

**Tuane Cristina Quintiliano Fernandes**  
[Projeto de cibersegurança em Python da DIO](https://www.dio.me/projects/simulando-um-malware-de-captura-de-dados-simples-em-python-e-aprendendo-a-se-proteger)  
Santander Cibersegurança do Zero à Prática

## Eu liberaria a venda da B03?

**Às 18h10, não.** A B03 já tinha sido vendida às 18h07. O problema é que o mapa das 18h00, mesmo recuperado sem nenhum erro, continua mostrando a poltrona como livre. Essa diferença foi o ponto de partida do meu estudo sobre recuperação e privacidade.

![Dois mapas da Sala Aurora indicam a mudança de livre para vendida na poltrona B03](images/mapas.png)

Consulte o [relato da prática em PDF](docs/Relatorio_Tuane.pdf) ou o [documento editável](docs/Relatorio_Tuane.docx). Para alternar os mapas, extraia o pacote e abra `evidencias/sala.html` no navegador. Os botões **18h00** e **18h10** mudam o mapa. O boletim ao lado descreve o turno inteiro.

## Três atendimentos fictícios

A Sala Aurora tem 12 poltronas. No começo do turno, A01, A02, B02 e C04 estavam vendidas. [O roteiro de teste](evidencias/roteiro_ficticio.txt) contém três sequências prontas e seus horários fictícios. O programa lê apenas essas sequências definidas em [bilheteria.py](bilheteria.py).

| Hora | O que a pessoa faz | Efeito na sala |
| --- | --- | --- |
| 18h07 | Troca o último dígito de B04 para B03 e confirma | A B03 é vendida. A B04 continua livre. |
| 18h08 | Começa a escolher C01 e cancela | Nenhuma venda é acrescentada. |
| 18h09 | Pede A02, que já estava ocupada | A reserva duplicada é recusada. |

O turno termina com cinco lugares vendidos e sete livres. A [memória do turno](evidencias/turno.json) registra o estado dos assentos, os controles de restauração e a contagem de eventos.

## Uma dúvida sobre o que o sistema guarda

![As três sequências fictícias geram quatro contagens para o boletim](images/atendimentos.png)

Um [keylogger](https://attack.mitre.org/techniques/T1056/001/) pode revelar também o que alguém corrigiu ou desistiu de confirmar. O exercício mostra essa exposição com um arquivo TXT sintético de **14 eventos**, dos quais dez representam caracteres e quatro são ações. Não há monitoramento de teclado real.

Para saber se o atendimento enfrentou dificuldades, bastam os [quatro indicadores](evidencias/indicadores.txt). Houve uma venda, um cancelamento, um conflito e uma correção. Uma venda e uma correção aconteceram no mesmo atendimento. Somar os quatro totais como se fossem quatro clientes daria uma interpretação errada.

O programa monta automaticamente um [boletim local em formato de e-mail](evidencias/boletim_local.eml) com a biblioteca [email do Python](https://docs.python.org/pt-br/3/library/email.message.html). Só quatro campos numéricos são admitidos. Testei um campo extra e o sistema o recusou. A mensagem não tem anexos, dados individuais ou envio externo. O TXT de demonstração permanece disponível para que se possa comparar os dois formatos.

Em uma situação real, um programa discreto pode passar despercebido pelo atendente. Eu investigaria um aplicativo sem função reconhecida que cria registros em segundo plano, principalmente se a estação também apresentar tráfego inesperado. O projeto trata a furtividade do ponto de vista da detecção. A [orientação da OWASP](https://cheatsheetseries.owasp.org/cheatsheets/Logging_Cheat_Sheet.html#data-to-exclude) sobre dados sensíveis em registros fundamenta a escolha de limitar o boletim.

## Se o acesso ao mapa for interrompido

Um [ransomware](https://attack.mitre.org/techniques/T1486/) pode tirar o acesso aos dados e usar essa indisponibilidade como pressão por pagamento. Na simulação há uma [mensagem fictícia de resgate](evidencias/aviso_exercicio.txt), sem bloqueio de documentos nem cobrança.

As duas versões do mapa são geradas em memória e passam por cifragem e recuperação com [AES-GCM](https://cryptography.io/en/stable/hazmat/primitives/aead/#cryptography.hazmat.primitives.ciphers.aead.AESGCM). Uma chave temporária atende a execução. Cada mapa usa um valor de uso único diferente com essa chave. O nome da sala e o horário autenticam o contexto da cópia. Ao informar outra sala na verificação, as duas tentativas foram rejeitadas com `InvalidTag`.

| Cópia recuperada | Tamanho antes de cifrar | Dados cifrados com autenticação | Conteúdo conferido |
| --- | ---: | ---: | --- |
| [18h00](evidencias/restaurado_18h00.csv) | 146 bytes | 162 bytes | 4 poltronas vendidas |
| [18h10](evidencias/restaurado_18h10.csv) | 148 bytes | 164 bytes | 5 poltronas vendidas |

A [referência do encerramento](evidencias/mapa_original.csv) coincide byte a byte com o mapa recuperado das 18h10. Nenhuma chave é gravada. Cada nova execução refaz a cena com dados inventados. A cópia anterior também passa no teste criptográfico. Para reabrir a bilheteria eu ainda precisaria comparar as vendas posteriores ao horário da cópia com uma fonte confiável.

## Como executar no Windows

Na pasta extraída que contém `bilheteria.py`, abra o PowerShell e use Python 3.12 ou compatível. A instalação da dependência pode precisar de internet.

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -B bilheteria.py
.\.venv\Scripts\python.exe -B -m unittest -v
```

Se o comando `py` não estiver disponível, tente `python` no lugar de `py -3`. Para Linux e macOS, crie o ambiente com `python3 -m venv .venv` e use `.venv/bin/python` nas linhas seguintes.

Uma nova pasta `sessao_...` contém os arquivos dessa rodada. O [gerador da página](sala.py) monta `sala.html` com as duas versões. A amostra aqui publicada foi gerada com Python 3.12.16 e cryptography 50.0.0.

Foram aprovados os [seis testes](evidencias/testes.txt) definidos em [test_bilheteria.py](test_bilheteria.py). Eles verificam o tratamento das escolhas, as versões restauradas, o vínculo com a sala, os dados permitidos no boletim, a ausência de escolhas individuais na mensagem e a geração de pastas independentes com a abertura de sockets bloqueada.

## O que eu faria na bilheteria

1. **Antes do turno**, manter antivírus e sistema atualizados, usar perfis sem privilégios administrativos e deixar uma cópia separada das vendas para conferência. Testar a restauração periodicamente.
2. **Ao receber um pedido urgente**, confirmar com o responsável pelo cinema em um contato conhecido. Um falso suporte pode tentar convencer a equipe a instalar uma atualização de última hora. A análise de um anexo duvidoso cabe à equipe técnica em uma sandbox isolada.
3. **Se houver indício de coleta indevida**, retirar a estação de uso, avisar a equipe responsável e preservar os registros. Revisar os alertas do antivírus e os destinos de rede. O firewall deve limitar saídas aos serviços necessários e registrar tentativas inesperadas.
4. **Antes de voltar a vender**, validar o ambiente recuperado, a hora da cópia e as últimas transações. Se a equipe suspeitar de exposição de credenciais, revogar sessões e renovar o acesso em equipamento confiável.

A pergunta que eu levaria para o atendimento é simples. Se uma pessoa chegar com um ingresso válido na mão, o meu mapa vai respeitar essa compra? É essa conferência que dá sentido à recuperação dos dados.

Orientações consultadas no CERT.br sobre [prevenção](https://cert.br/docs/ransomware/proteger/), [detecção](https://cert.br/docs/ransomware/detectar/) e [resposta a incidentes](https://cert.br/docs/ransomware/responder/).
