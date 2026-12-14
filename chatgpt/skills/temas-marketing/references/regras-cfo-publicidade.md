# Regras de publicidade do CFO (Código de Ética Odontológica)

Base: Resolução CFO 118/2012, Capítulo XVI (arts. 41 a 45), com as alterações da **Resolução CFO-SEC 271/2025** (Resolução 271 lida no site do CFO em 29/11/2026; arts. 41 a 45 lidos em cópia publicada em site de legislação). Essa resolução, por decisão do CADE, mudou o inciso XIV do art. 44 (retirou cartão ou caderno de descontos, mala direta pela internet e sites promocionais ou de compras coletivas), reescreveu o inciso VIII do art. 20 (oferecer serviços como brinde, premiação e sorteios) e o inciso X do art. 20 (vale-presente e atividades mercantilistas) e revogou o inciso XIII do art. 32. **Outras resoluções podem ter alterado o Código depois; confirme a versão vigente no site do CFO e com o CRO.** Esta lista é de apoio e não substitui o texto oficial.

## Obrigatório (art. 43)
Nome e número de inscrição do profissional (ou da pessoa jurídica, com o responsável técnico) e o nome da profissão. Pode constar: áreas de atuação e técnicas **precedidas do título da especialidade registrada ou de "clínico geral"**, especialidades inscritas, títulos acadêmicos, endereço, telefone, horário, convênios, logomarca.

## Infrações éticas (art. 44, resumo)
| Inciso | O que não fazer |
|---|---|
| I | Publicidade enganosa ou abusiva; **expressões ou imagens de "antes e depois"**; **preços**; **serviços gratuitos**; **modalidades de pagamento**; formas que comercializem a Odontologia |
| II | Anunciar títulos, qualificações ou especialidades que não possua ou que o CFO não reconheça |
| III | Anunciar técnicas, terapias ou áreas de atuação sem comprovação científica, ou equipamentos sem registro |
| IV | Criticar técnicas de outros profissionais como inadequadas ou ultrapassadas |
| V | Dar consulta, diagnóstico ou prescrição de tratamento, ou divulgar resultados clínicos, por veículo de comunicação de massa; a participação deve ter caráter exclusivo de esclarecimento e educação |
| VI | Divulgar nome, endereço ou elemento que identifique o paciente sem consentimento livre e esclarecido, e nunca para autopromoção |
| VII | Aliciar pacientes, oferta por informação falsa, irregular ou imoral, concorrência desleal; uso da expressão "popular" |
| VIII | Induzir a opinião pública a crer que exista reserva de atuação clínica |
| IX | Oferecer trabalho gratuito com intenção de autopromoção; promover trocas de favores |
| X | Anunciar serviços como prêmio de concurso ou pela compra de outros bens (**sorteios**) |
| XII | Expor ao público leigo artifícios de propaganda para granjear clientela, em especial **imagens e/ou expressões "antes, durante e depois"** |
| XIII | Programas de comercialização coletiva nos veículos de comunicação |
| XIV (redação da Res. 271/2025) | Divulgar e oferecer serviços com finalidade de aliciamento por telemarketing ativo à população em geral, caixas de som portáteis ou em veículos, plaqueteiros e outros meios de concorrência desleal e desvalorização da profissão |
| Art. 20, VIII (Res. 271/2025) | Permitir o oferecimento, ainda que indireto, de serviços como brinde, premiação e sorteios |

## Atenção a descontos
A Res. 271/2025 retirou do inciso XIV a proibição específica de cartão de desconto e de sites promocionais, mas o inciso I do art. 44 continua vedando publicidade com preços, serviços gratuitos e modalidades de pagamento, e o art. 20, VIII trata de brinde, premiação e sorteio. O alcance prático para descontos depende de interpretação do CFO e do CRO: **pergunte ao CRO antes de divulgar qualquer desconto**.

## Como a skill usa isto
- `scripts/marketing.py checar "texto"` procura expressões de risco (antes e depois, preço, desconto, grátis, sorteio, "popular", "o melhor", "garantido", "100% seguro", "indolor" etc.) e aponta o inciso. É um **filtro de palavras, não uma análise jurídica**: ele pode errar para mais ou para menos.
- Toda sugestão de tema é educativa e sem promessa de resultado.
- A autorização de imagem do paciente (skill `termos-consentimento`) não libera o que o art. 44 proíbe.
- Resoluções específicas (harmonização orofacial, produtos, áreas de atuação, telessaúde) mudam com frequência: confira as vigentes antes de divulgar.
