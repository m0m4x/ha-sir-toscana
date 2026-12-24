# SIR CFR Toscana per Home Assistant

[![GitHub release](https://img.shields.io/github/v/release/m0m4x/ha-sir-toscana?display_name=tag)](https://github.com/m0m4x/ha-sir-toscana/releases)
[![HACS validation](https://github.com/m0m4x/ha-sir-toscana/actions/workflows/validate.yml/badge.svg)](https://github.com/m0m4x/ha-sir-toscana/actions/workflows/validate.yml)
[![hassfest](https://github.com/m0m4x/ha-sir-toscana/actions/workflows/hassfest.yml/badge.svg)](https://github.com/m0m4x/ha-sir-toscana/actions/workflows/hassfest.yml)

**SIR CFR Toscana** porta in Home Assistant le misure della rete meteo-idrologica della Regione Toscana. Puoi monitorare più stazioni e scegliere i dati da acquisire per ciascuna, senza chiavi API né configurazione YAML.

| Tipologia | Misure disponibili |
| --- | --- |
| Anemometria | Velocità e direzione del vento |
| Pluviometria | Precipitazioni cumulate, intervalli di tre ore e tempi di ritorno |
| Termometria | Temperatura dell’aria |
| Igrometria | Umidità relativa |
| Radiometria | Radianza in W/m² |
| Idrometria | Livello idrometrico e altri dati pubblicati dalla stazione |
| Nivometria | Altezza della neve |
| Freatimetria | Livello della falda in metri rispetto al piano campagna |

**Ogni 15 minuti** Home Assistant invia una sola richiesta per stazione, condivisa da tutti i sensori. La frequenza delle rilevazioni dipende dalla stazione e dallo strumento.

## Acquisizione dei dati

La ricerca delle stazioni avviene mediante i cataloghi JSON esposti dall'endpoint `actions.php?action=list`. L’integrazione unisce il [catalogo generale](https://www.cfr.toscana.it/monitoraggio/actions.php?action=list&type_gauge=) agli elenchi di [idrometria](https://www.cfr.toscana.it/monitoraggio/actions.php?action=list&type_gauge=idro) e [freatimetria](https://www.cfr.toscana.it/monitoraggio/actions.php?action=list&type_gauge=freati), che includono stazioni assenti dall’elenco generale. Le tre richieste avvengono in parallelo solo quando aggiungi una stazione.

**Aggiorna e riavvia Home Assistant.** Le configurazioni esistenti conservano nomi, tipologie selezionate e identificativi delle entità. Le misure continuano a provenire da `actions.php?action=station`. Non occorre aggiungere di nuovo le stazioni.

## Installazione

### HACS

[![Apri SIR CFR Toscana in HACS](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=m0m4x&repository=ha-sir-toscana&category=integration)

1. Apri il repository con il pulsante. Per aggiungerlo a mano, in **HACS → ⋮ → Repository personalizzati** inserisci `https://github.com/m0m4x/ha-sir-toscana` e scegli **Integrazione**.
2. Scarica **SIR CFR Toscana** e riavvia Home Assistant.

### Manuale

Scarica lo ZIP dei sorgenti dall’[ultima release](https://github.com/m0m4x/ha-sir-toscana/releases/latest). Copia la cartella `custom_components/sir_toscana` sotto `/config/custom_components/`. Verifica che il percorso sia `/config/custom_components/sir_toscana/manifest.json` e riavvia Home Assistant.

## Configurazione

[![Aggiungi SIR CFR Toscana a Home Assistant](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=sir_toscana)

1. Apri **Impostazioni → Dispositivi e servizi → Aggiungi integrazione** e cerca **SIR CFR Toscana**.
2. Cerca per nome, comune, sigla della provincia o codice identificativo della stazione. Seleziona una voce dall’elenco e premi **Invia**. Per le stazioni omonime verifica il codice `TOS…`.
3. Scegli almeno una tipologia e premi **Invia**. Home Assistant preseleziona tutte quelle disponibili per la stazione.
4. Ripeti la procedura per ogni altra stazione. Ogni stazione corrisponde a un dispositivo.

| Scelta della stazione | Selezione delle misure |
| --- | --- |
| ![Prato Università con comune, provincia e codice SIR](https://raw.githubusercontent.com/m0m4x/ha-sir-toscana/main/docs/images/config-flow-station.png) | ![Le quattro tipologie disponibili per Prato Università](https://raw.githubusercontent.com/m0m4x/ha-sir-toscana/main/docs/images/config-flow-data-types.png) |

## Come leggere i sensori

Per [Prato Università](https://www.cfr.toscana.it/monitoraggio/actions.php?action=station&id=TOS01001205), selezionando vento, temperatura e umidità, ottieni quattro misure e tre sensori diagnostici. Il vento ha due misure, velocità e direzione, con la stessa ora di rilevazione.

<img src="https://raw.githubusercontent.com/m0m4x/ha-sir-toscana/main/docs/images/device-overview.png" width="460" alt="Misure e orari di rilevazione di Prato Università">

- In **Diagnostica** trovi la data e l’ora dell’ultima misura di ciascuno strumento. Il SIR pubblica i [dati di monitoraggio](https://www.cfr.toscana.it/termometria-pub) in ora solare e senza validazione. L’integrazione mantiene l’orario della fonte.
- Lo stato **Sconosciuto** indica che nella risposta della stazione manca il valore o il campo. L’integrazione non ripropone la misura precedente. Anche la data convenzionale del 1° gennaio 1970 viene ignorata.
- Lo stato **Non disponibile** indica che l’aggiornamento della stazione è fallito. Home Assistant riprova al ciclo successivo.

I sensori seguono i campi della singola stazione. Eventuali nuovi campi delle tipologie scelte vengono aggiunti automaticamente. Alcune elaborazioni visibili nelle tabelle del portale possono mancare nella risposta della stazione.

## Risoluzione dei problemi

Se compare l’avviso **L’elenco è parziale**, puoi selezionare le stazioni già caricate. Se la tua manca, chiudi e riapri la configurazione per ricaricare gli elenchi. Una stazione presente in catalogo può essere temporaneamente priva di misure. Per verificare la risposta del SIR, apri il collegamento a Prato Università e sostituisci il parametro `id` con il codice della tua stazione.

Se il problema persiste, cerca `custom_components.sir_toscana` in **Impostazioni → Sistema → Registri**. Per [segnalare un problema](https://github.com/m0m4x/ha-sir-toscana/issues), indica le versioni di Home Assistant e dell’integrazione, il codice SIR, la tipologia e l’ora dell’osservazione.

## Fonti e licenza

I dati provengono dal [Servizio Idrologico Regionale – Centro Funzionale Regionale della Toscana](https://www.cfr.toscana.it/). Gli endpoint del portale possono cambiare. Il progetto è indipendente dalla Regione Toscana.

Codice distribuito con [licenza MIT](https://github.com/m0m4x/ha-sir-toscana/blob/main/LICENSE) · [Cronologia delle versioni](https://github.com/m0m4x/ha-sir-toscana/blob/main/CHANGELOG.md)
