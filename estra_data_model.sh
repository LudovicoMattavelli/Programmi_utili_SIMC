#!/bin/bash
###
# ============================================================================
# Estrazione Dati dei Modelli in arkiope o arkivione
# ============================================================================
# Description
# -----------
# Sript per scaricare i dati dei modelli presenti su arkiope.metarpa:8090/dataset 
# (o arkivione.metarpa) utilizzando arkimet (https://github.com/ARPA-SIMC/arkimet)
#
# Features
# ------
# - Definizione dei parametri di input/output
# - Query dei dati 
#
# History
# -------
# - Created     : 2025-07-04 
# - Last Mod.   : 2025-09-10
# - Last Check  : 2025-09-10  ->  Tutto funziona correttamente!

# Author
# ------
# - lmattavelli@arpae.it
#
# Todo
# -----
# Aggiungo la possibilità di scegliere un modello singolo da un unico file.naml con tutti gli urls
###

# ---------------------------------------------------------------------
# Parametri di input e output
# ---------------------------------------------------------------------
# Nome della dir con i file costanti
DIR_c=Files_input_costanti
# Carica nome del file contenente i due indirizzi del modello d'interesse
dir_url=arkiope_arkivione_naml
modello_url=icon_2I_urls.naml

# Parametri per la query
Data_in="2025-05-01"
Data_fin="2025-05-02"
run="0"
prodotto="tp"
level="g00"
timerange="Timedef,,1,24h"

# Parametri per la definizione dei file di output
modello="icon_2I"
prod_name=$prodotto

# Costruzione del nome della dir e del file di output
output_file="${modello}_${prod_name}_${level}_${timerange}_${run}_${Data_in}_${Data_fin}.grib"
output_dir="Dati_estratti/Data_${Data_in}_${Data_fin}"

# Crea la cartella se non esiste
mkdir -p "$output_dir"

# ---------------------------------------------------------------------
# Query dei dati 
# ---------------------------------------------------------------------
# Eseguo la query
arki-query \
  --data "Reftime:>=${Data_in},<=${Data_fin},=${run}; \
          product:${prodotto}; \
	  level:${level}; \
          timerange:${timerange}" \
 	$(cat $DIR_c/$dir_url/$modello_url) > "$output_dir"/"$output_file"



