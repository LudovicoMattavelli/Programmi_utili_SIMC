#!/bin/bash
###
# ============================================================================
# Estrazione Dati Osservati da arkioss.metarpa
# ============================================================================
# Description
# -----------
# Sript per scaricare i dati osservati dalle stazioni presenti su arkioss.metarpa 
# utilizzando arkimet e altre funzioni simc
#
# Features
#
# History
# -------
# - Created     : 2025-07-02 
# - Last Mod.   : 2025-09-10
# - Last Check  : 2025-09-10  ->  Tutto funziona correttamente!

# Author
# ------
# - lmattavelli@arpae.it
#
# Todo
# -----
# Aggiungo selezione area o specifica stazione  
###

# ---------------------------------------------------------------------
# Parametri di input e output
# ---------------------------------------------------------------------
# Dir con files input costanti (DO NOT CHANGE)
DIR_c=Files_input_costanti
# Carica nome del file contenente tutti gli indirizzi di arkioss.metarpa
namelist=arkioss.naml

# Parametri per la query
Data_in="2025-06-30"
Data_fin="2025-07-01"
prodotto="t" 
# Codici per il prodotto richiesto. Per altri codici vedi (http://meteozen.metarpa/simcstations/variable/)
id="158"
bcode="B12101"

# Definisce dir e file di output
output_file_bufr="Staz_${prodotto}_${Data_in}_${Data_fin}.bufr"
output_file_csv="Staz_${prodotto}_${Data_in}_${Data_fin}.csv"
output_dir="Dati_estratti/Data_${Data_in}_${Data_fin}"
# Se non esiste, crea la dir
mkdir -p "$output_dir"

# ---------------------------------------------------------------------
# Query dei dati 
# ---------------------------------------------------------------------
# Creo un database locale in memoria
dbafile=$(mktemp -p /dev/shm)
dbaDsn="sqlite:${dbafile}"
dbadb wipe --dsn=${dbaDsn} ${DIR_c}/repinfo.csv

# Faccio query dei dati 
arki-query\
         --data "Reftime:>=${Data_in}, <=${Data_fin};\
                 product:VM2,${id}"\
		 $(cat $DIR_c/$namelist) | meteo-vm2-to-bufr | dbadb import --fast --dsn=$dbaDsn # Se volessi salvare anche il file bufr # sostituisco riga 63 con: $(cat $DIR_c/$namelist) | meteo-vm2-to-bufr > "$output_dir/$output_file_bufr"
# e aggiungo poi:
#cat "$output_dir/$output_file_bufr" | dbadb import --fast --dsn=$dbaDsn

# Converto in csv:  # n.b:B01019=stazione
v7d_transform\
         --input-format=dba --output-format=csv\
         --csv-variable=${bcode}',B01019,B07030,' --csv-header=1 \
          ${dbaDsn} "$output_dir/$output_file_csv"
# Old code:	  --anavariable-list=B07001,${bcode} ${dbaDsn} "$output_dir"/"$output_file"

