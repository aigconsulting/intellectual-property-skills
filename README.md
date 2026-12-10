# Intellectual Property Skills

Cinque skill per inventario IP, ricerca brevettuale preliminare, marchi e design, strategie di tutela e licenze. Consultare gli SKILL.md e il [contratto comune](references/ip-contract.md). Non sostituisce consulenza legale o ricerche professionali di freedom to operate. Validazione agentica e integrazione applicativa separate.

## Pilota: ip-asset-inventory
`ip-asset-inventory` è la prima skill rafforzata: procedura in 9 passi, [modello di output](ip-asset-inventory/references/inventory-template.md), [esempio sintetico](ip-asset-inventory/references/example-inventory.json) e [casi di prova](ip-asset-inventory/references/test-cases.md) (definiti, non ancora eseguiti con un agente). `scripts/validate_inventory.py` controlla: titolare verificato solo con registro, contratto o documento esaminato e datato; dati di registrazione solo con un registro esaminato e mai per know-how e segreti; scadenza solo con fonte e sempre da confermare; campi non forniti `null`; nessun campo di brevettabilità, novità, libertà di attuazione o valore. Non valuta la correttezza giuridica. Le altre quattro skill restano invariate.
