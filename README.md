# Event Sourcing Store

Event store **append-only** com **concorrência otimista**,
**snapshots** e **replay de agregados** — a infraestrutura central de
event sourcing, implementada do zero, com um agregado real (conta
bancária) provando o uso de ponta a ponta.

## Problema resolvido

Em event sourcing, o estado nunca é armazenado diretamente: ele é
sempre inferido reproduzindo a sequência de eventos de um stream. Esta
biblioteca fornece o armazenamento append-only dos eventos (com
proteção contra escritas concorrentes conflitantes), os snapshots para
evitar reproduzir o histórico inteiro a cada reconstrução, e a função
de replay que junta as duas coisas.

## Funcionalidades

- **`EventStore.append`** (`store.py`): exige a versão esperada do
  stream; se outro escritor já tiver avançado o stream, levanta
  `ConcurrencyError` em vez de sobrescrever eventos silenciosamente
  (controle de concorrência otimista, como no EventStoreDB/Marten).
- **`EventStore.read_stream`**: lê os eventos de um stream, com
  suporte a `since_version` para ler só os eventos posteriores a um
  ponto (usado pelo replay com snapshot).
- **`SnapshotStore`** (`snapshot.py`): guarda o estado materializado de
  um stream numa versão específica.
- **`rebuild_state`** (`replay.py`): reconstrói o estado atual de um
  agregado partindo do último snapshot (se houver) e aplicando só os
  eventos posteriores — genérico, funciona com qualquer função
  `apply_event(estado, evento) -> novo_estado`.
- **Exemplo real** (`bank_account_example.py`): uma conta bancária cujo
  saldo é inteiramente inferido dos eventos `AccountOpened`,
  `MoneyDeposited` e `MoneyWithdrawn` — nunca armazenado diretamente.

## Arquitetura

```
src/event_store/
├── event.py                   # modelo do evento
├── store.py                      # event store append-only + concorrencia otimista
├── snapshot.py                       # snapshot store
├── replay.py                            # reconstrucao generica de agregados
└── bank_account_example.py                 # agregado de exemplo real
```

Zero dependências.

## Instalação

```bash
pip install -r requirements.txt
```

## Uso

```python
from event_store import EventStore, SnapshotStore, rebuild_state
from event_store.bank_account_example import apply_bank_account_event

store = EventStore("eventos.db")
store.append("conta-1", "AccountOpened", {"owner": "Maria"}, expected_version=0)
store.append("conta-1", "MoneyDeposited", {"amount": 200.0}, expected_version=1)

estado = rebuild_state("conta-1", store, apply_bank_account_event, initial_state={})
print(estado)  # {'owner': 'Maria', 'balance': 200.0}
```

## Testes

```bash
pytest
```

Os testes cobrem append e leitura de stream, incremento de versão,
`ConcurrencyError` ao usar uma versão esperada desatualizada,
independência entre streams diferentes, salvar/carregar/sobrescrever
snapshot, e a reconstrução completa do agregado de conta bancária
tanto do zero (reproduzindo todos os eventos) quanto a partir de um
snapshot (reproduzindo só os eventos posteriores a ele) — provando que
os dois caminhos chegam ao mesmo estado final.

## Limitações conhecidas

- SQLite local, sem replicação nem particionamento — adequado para
  estudo e para aplicações de porte pequeno/médio, não para a escala
  de um event store distribuído de produção.
- Sem projeções assíncronas (read models) nem publicação de eventos
  para consumidores externos — o escopo aqui é o armazenamento e
  reconstrução do próprio agregado.

## Licença

MIT — ver [LICENSE](LICENSE).
