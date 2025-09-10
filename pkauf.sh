#!/bin/bash
#SBATCH --partition=serial   
#SBATCH --ntasks=3           
# Namelist
dir_data="Data_2025-03-01_2025-05-31"
file_stazioni_bufr="Staz_165_or_166_or_770_or_746_2025-03-01_2025-05-31.bufr"
file_orographyORlandseamask_modello_grib="icon_2I_TopoLSM.grib2"
file_modello_grib="icon_2I_vmax_g10_Timedef,,2_2025-03-01_00_2025-05-31_12.grib"
# File costanti usati per l’interpolazione
ANA="$dir_data"/"$file_stazioni_bufr"                  # File BUFR con coordinate dei punti delle stazioni usate
ORO="$dir_data"/"$file_orographyORlandseamask_modello_grib"       # File GRIB con orografia e land sea mask di riferimento (quindi del modello) 
INP="$dir_data"/"$file_modello_grib"
# Imposto comportamento dello script
set -e  
set -x  

# Definisco la funzione con cui preparo un file GRIB settando un campo di superficie
prepare_surf() {
    # $1: file di input
    # $2: file di output
    grib_set -s typeOfSecondFixedSurface=255 $1 $2
}

# Definisco la funzione con cui interpolo dei dati di vento
interp_wind_pkauf() {
    # Uso vg6d_getpoint_pkauf per interpolare da griglia su coordinate del file ANA
	#rispetto alla griglia del file ORO
    /usr/bin/time /usr/libexec/libsim/vg6d_getpoint_pkauf \
        --coord-file-grid=$ORO \
        --coord-file=$ANA \
        --coord-format=BUFR \
        $1 $2  # $1 = file input, $2 = file output
}
interp_wind_near() {
    # Altra interpolazione, con trasformazione “inter” e sottotipo “near” (NON CHIARO)
    /usr/bin/time vg6d_getpoint \
        --trans-type=inter \
        --sub-type=near \
        --coord-file=$ANA \
        --coord-format=BUFR \
        $1 $2  # $1 = input, $3 = output
}
# prepare_surf lfff00000000c_HSURF-LSM lfff00000000c_surf
# grib_copy -w dataDate=20161009 estrazioni_SPHERA/Tdeep_10uv/2016/201610_ten1_Tdeep_10uv uvte>


# Definisco la funzione con cui estraggo dati mensili da un archivio
	#Ludo: Al momento l'ho rimossa. 

# Interpolazione 
interp_wind_near $INP  ${INP%.grib}_np.bufr
interp_wind_pkauf $INP ${INP%.grib}_pk.bufr
