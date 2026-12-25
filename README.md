# Regole di Decoder Pratiche Burocratiche

Aliquote e importi usati dai calcoli dell'app. Sono dati pubblici.

- `regole.json`: le regole leggibili. Si modifica questo e si aumenta `numero` di 1. `anno` è l'anno a cui si riferiscono gli scaglioni IRPEF.
- `regole-firmate.json`: la versione firmata che l'app scarica. Si crea da sola, non va modificata a mano.

Se un numero cambia troppo o manca una voce, la firma si ferma e le app tengono le regole di prima.
