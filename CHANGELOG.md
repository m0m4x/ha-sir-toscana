# Changelog

## 0.3.1

- Ripristinata la comunicazione con il servizio regionale mediante l'aggiornamento degli endpoint al dominio `www.cfr.toscana.it` ([#2](https://github.com/m0m4x/ha-sir-toscana/issues/2), [#3](https://github.com/m0m4x/ha-sir-toscana/pull/3)).
- Aggiornati i riferimenti al portale nella documentazione.
- Le configurazioni esistenti rimangono invariate.

Grazie a @de666 per la segnalazione del nuovo indirizzo e a @iw5edv per la correzione.

## 0.3.0

- L’elenco delle stazioni usa i cataloghi JSON del SIR. Le stazioni con lo stesso nome restano distinte grazie al codice SIR. [Segnalazione #1](https://github.com/m0m4x/ha-sir-toscana/issues/1)
- La ricerca accetta nome, comune, provincia e codice. Un avviso segnala eventuali elenchi parziali.
- Aggiunta la freatimetria con il livello della falda rispetto al piano campagna e la data di rilevazione.
- Le date fittizie del 1° gennaio 1970 appaiono come sconosciute.
- Le configurazioni esistenti mantengono gli identificativi e le tipologie scelte.

## 0.2.2

- L’integrazione prende il nome di **SIR CFR Toscana**. Il dominio `sir_toscana` e il repository rimangono invariati.

## 0.2.1

- Aggiunta la selezione delle tipologie di dati disponibili per ogni stazione. Le configurazioni precedenti continuano ad acquisire tutti i dati.
- Aggiunta la radiometria con la radianza in W/m².
- Corretta la lettura del nome della stazione nella tabella idrometrica.

## 0.1.1

- Prima versione pubblica con installazione tramite HACS, scelta della stazione dall’interfaccia, sensori dinamici e aggiornamento ogni 15 minuti.
