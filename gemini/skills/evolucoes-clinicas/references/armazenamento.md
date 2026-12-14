# Onde registrar (destino configurável)

Pergunte na primeira vez. O profissional escolhe e pode trocar depois.

| Destino | Como funciona | Observações |
|---|---|---|
| Pasta no Google Drive | Um arquivo por atendimento, na pasta indicada | Requer o acesso do Google Drive. Confirme a conta antes de salvar |
| Pasta no computador | Um arquivo por atendimento | Só em ambiente com acesso a pastas (programa instalado no computador) |
| Só copiar e colar | Entrega o texto, sem guardar | Padrão quando nada foi configurado |
| Sistema de prontuário | Texto pronto para colar, no formato do sistema | Pergunte: qual sistema, campo único ou separado por bloco, texto/Word/PDF. Sem integração automática: o profissional cola ou importa |

## Convenção compartilhada com a skill documentos-clinicos
- Mesma pasta (ou subpasta por paciente, se o profissional preferir) para evoluções e PDFs.
- Nome: `AAAA-MM-DD_Tipo_Nome_Sobrenome.ext`. Exemplos: `2026-11-27_Procedimento_Maria_Silva.txt`, `2026-11-27_Atestado_Maria_Silva.pdf`.
- Sem dados clínicos no nome do arquivo.
- Se o profissional pedir "histórico", a leitura é só nessa pasta.

## Privacidade (LGPD)
Dado de saúde é sensível. Ele fica só no destino escolhido, sob responsabilidade do profissional. A skill não guarda nada dentro de si, não envia a terceiros e pede confirmação antes de salvar em conta nova.
