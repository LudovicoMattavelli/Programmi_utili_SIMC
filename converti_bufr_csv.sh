#!/bin/bash
# By Ludo(lmattavelli@arpae.it)
# Il programma DOVREBBE prendere un file bufr e convertirlo in un csv
# TODO: Bcode da sistemare
# DA TESTARE
# Last modify: 2025-07-16

dir="Data_2025-03-01_2025-05-31"
# Costruzione del nome del file bufr
input_file_bufr="${dir}/icon_2I_vmax_g10_Timedef,,2_2025-03-01_00_2025-05-31_12_np.bufr"
# Costruzione del nome del file csv
output_file_csv=${input_file_bufr%.bufr}.csv
#Creo un database locale in memoria :
dbafile=$(mktemp -p /dev/shm)
dbaDsn="sqlite:${dbafile}"
dbadb wipe --dsn=${dbaDsn} repinfo.csv

# Trasformo il file bufr in uno temporaneo
dbadb import --fast --dsn=$dbaDsn < "$input_file_bufr"
# A:pro python formato del csv ristretto N.B: 
v7d_transform\
	 --input-format=dba --output-format=csv\
	  --csv-header=1  ${dbaDsn} "$output_file_csv"
#A: formato del csv esteso contenente tutti i dati di anagrafica stazione
#A: v7d_transform --input-format=dba --output-format=csv  ${dbaDsn} temperature.csv

