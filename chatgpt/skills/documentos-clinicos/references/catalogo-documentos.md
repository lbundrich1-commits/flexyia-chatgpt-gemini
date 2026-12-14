# Catálogo de documentos clínicos (rascunho v1, 27/11/2026)

Base oficial: **CFO, Manual do Prontuário do Paciente em Odontologia (2026)**, anexos 6, 7, 8 e 9, e **Anvisa, modelo vigente (versão 2) da Receita de Controle Especial**, obrigatório para impressões desde 18/05/2026.
Estado: [x] layout rascunhado em `scripts/gerar.py` · [ ] a fazer.

## Receitas
| Documento | Base | Estado | Observação |
|---|---|---|---|
| Receita simples | CFO Anexo 7; Lei 5.991/73 | [x] | Campos: cabeçalho, paciente (nome, RG/CPF, nascimento, endereço, telefone), uso interno/externo, medicamento, posologia, recomendações, local e data, assinatura e carimbo |
| Receita de controle especial (2 vias) | Anvisa v2 (RDC 1.000/2025); CFO Anexo 7 | [x] | Emitente, paciente (nome + CPF/passaporte), prescrição, data, assinatura, comprador (impressão opcional), "1ª via farmácia / 2ª via paciente". Verso (dispensação) é preenchido pela farmácia. **O CFO recomenda entregar também uma receita simples ao paciente**, porque a farmácia retém uma via |
| Receita simples complementar (para o paciente) | CFO Anexo 7 | [ ] | Gerada junto com a de controle especial, se você quiser |
| Receita magistral (2 partes: farmácia e paciente) | CFO Anexo 7 | [ ] v1.1 | |
| Notificação de receita B (talonário azul) | Anvisa | fora | É impresso oficial numerado, não é gerado por nós. Emissão eletrônica via SNCR desde 30/09/2026, assunto de versão futura |

## Atestados e declarações (CFO Anexo 6)
| Documento | Estado | Observação |
|---|---|---|
| Atestado odontológico simples (fins específicos, horário, afastamento) | [x] | Modelo 1 do CFO |
| Atestado com repouso e CID (CID só se o paciente pedir, com registro "CID autorizado por") | [~] | CID já suportado; texto de repouso domiciliar por horas a acrescentar |
| Atestado de paciente menor, pedido pelo responsável legal | [~] | Suportado; variante de repouso em dias a acrescentar |
| Declaração de comparecimento | [x] | |
| Declaração de acompanhamento (responsável legal) | [x] | Equivale ao "atestado de acompanhante" que você citou |
| "Atestado cirúrgico" | [ ] | A confirmar: é o atestado com repouso após cirurgia? |

Regras do CFO a embutir: usar finalidade específica (evitar "para os devidos fins"); identificar paciente por RG ou CPF; não incluir diagnóstico nem tratamento, só frases genéricas; guardar cópia no prontuário com "ciente / de acordo"; atestar apenas o que foi efetivamente realizado (falso atestado é falta ética e crime).

## Encaminhamentos e pareceres (CFO Anexo 8)
| Documento | Estado | Observação |
|---|---|---|
| Encaminhamento médico (pedido de avaliação e parecer, "apto ao procedimento?") | [x] | Serve como pedido de liberação/risco cirúrgico |
| Encaminhamento odontológico (para outro colega/especialidade) | [x] | O CFO pede registrar se o paciente **retorna** (só avaliação) ou **não retorna** (avaliação e conduta): campo `retorno` já existe |

## Exames e relatório (sem modelo no CFO; layout próprio)
| Documento | Estado | Observação |
|---|---|---|
| Solicitação de exames, com blocos | [x] layout | Blocos propostos: pré-operatório simples, pré-operatório complexo, função renal, função hepática, sorologias. **O conteúdo de cada bloco só entra depois da sua aprovação** |
| Relatório odontológico | [x] layout | Texto ditado, revisado por você |
| Requisição de exame anatomopatológico (biópsia) | [ ] | Sugestão, é relevante para estomatologia |

## Recibos (CFO Anexo 9) — versão 1.1
- Recibo de entrega de documentos, exames e modelos (radiografias, tomografia, fotografias, escaneamento, modelo de gesso, laudos).
- Recibo de entrega de cópia de prontuário.

## Fora desta skill
- **Termo de consentimento (TCLE)**, **autorização de uso de dados, imagens e voz**, **contrato**, **ficha clínica**, **plano de tratamento**: o manual do CFO traz modelos (Anexos 1, 2, 3, 10). Entram na skill de Termos de consentimento.
- **Laudo** de imagem: Pro (junto com a análise de radiografia/tomografia).
- **Assinatura digital**: adiada.

## Nota sobre modelos antigos de receita especial
Muitos modelos em circulação são o **antigo**, da Portaria 344/98, com bloco "Identificação do fornecedor". A Anvisa revogou esse modelo e o atual (versão 2) tem outra organização: emitente, paciente, prescrição, data, assinatura do prescritor, comprador (opcional) e, no verso, os dados da dispensação. O gerador segue o modelo atual.
