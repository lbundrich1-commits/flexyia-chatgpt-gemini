# Formato do bloco de preços

Um único objeto JSON com a lista `cotacoes`. Cada item é a média de **uma plataforma** para **um material**.

```json
{
  "cotacoes": [
    {
      "material": "Luva de procedimento",
      "unidade": "luva",
      "plataforma": "Dental Cremer",
      "preco_unitario": 0.32,
      "data": "2026-11-30",
      "itens": [
        {"nome": "Luva látex com pó, caixa 100", "preco_embalagem": 21.99, "unidades_embalagem": 100, "link": "https://..."},
        {"nome": "Luva látex sem pó, caixa 100", "preco_embalagem": 40.64, "unidades_embalagem": 100, "link": "https://..."}
      ]
    }
  ]
}
```

- `material`: o mesmo nome do pedido. O app casa pelo nome, sem acento e sem diferença de maiúsculas. Nome novo cria material novo.
- `unidade`: a unidade de cálculo do pedido.
- `plataforma`: o nome da loja como está no pedido.
- `preco_unitario`: média dos preços por unidade dos itens, com ponto decimal. 3 casas se o valor for menor que 1.
- `data`: AAAA-MM-DD, dia da pesquisa.
- `itens`: de 1 a 8 itens usados na média. `link` só com `https://`.
- Material sem preço confiável: **não entra** na lista. Explique no resumo.

## Unidades de cálculo comuns
| Material | Unidade |
|---|---|
| Luva de procedimento | luva (caixa de 100 = 100 luvas) |
| Luva cirúrgica estéril | par |
| Lâmina de bisturi, agulha, sugador, gaze, máscara, gorro, babador, rolete de algodão, broca, dique | un |
| Fio de sutura | un (envelope) |
| Resina composta, cimento | g |
| Ácido, adesivo | ml |
| Anestésico local | tubete |

Se a embalagem informa só o peso total ou só o volume, use `g` ou `ml` e confira a conta.

## Planilha do Drive (Levar à planilha)
O botão **Levar à planilha** do app gera `procedimentos`, `materiais` e `hora`. As colunas seguem `plano/esquema-planilha.json` (abas `Procedimentos` e `Materiais`). A planilha só recebe linhas novas. Vale a última linha de cada `id`.
