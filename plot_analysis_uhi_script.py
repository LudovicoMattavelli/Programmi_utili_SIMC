#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
 Urban Heat Island Analysis and Plotting Script
============================================================

Description
-----------
Script per analizzare l'effetto UHI (Urban Heat Island) confrontando:
- simulazioni con TU_ON e TU_OFF
- osservazioni di una coppia di stazioni (urbana e rurale)

Per funzionare il codice va eseguito nella stessa dir in cui saranno presenti 
una cartella 'dir/data_inzio' definita nella parte dei parametri input e una 
cartella 'Immagini/UHI_effect' per salvare l'output.

Features
--------
- Lettura dataset grib TUON/TUOFF e file osservazioni 
- Estrazione delle serie temporali per una stazione urbana e una rurale
- Calcolo le differenze UHI modello/obs
- Plot della serie temporale di UHI effect: TU_ON vs TU_OFF vs Obs
- Plot della serie temporale della T2m: TU_ON vs TU_OFF vs Obs

History
-------
- Created     : 2025-07-21 
- Last Mod.   : 2025-09-10 
- Last Check  : 2025-09-10  -> Tutto funziona correttamente!

TODO: Sistemo Appendice!

Author
------
lmattavelli@arpae.it
"""

# ---------------------------------------------------------------------
# Librerie
# ---------------------------------------------------------------------
import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
import geopandas as gpd
from matplotlib.colors import BoundaryNorm, ListedColormap
import matplotlib.dates as mdates
from datetime import datetime
import pandas as pd
import os

# ---------------------------------------------------------------------
# Parametri grafici
# ---------------------------------------------------------------------
f_base = 19
f_title = f_base + 2
f_assi = f_base - 2
f_ticks = f_base - 4
imm_a = 12
imm_b = 6
unità_di_misura  = '°C'

#----------------------------------------------------------------------
# Funzione di ploting
# ---------------------------------------------------------------------
def plot_series(grib_A_time, grib_A_data,
                grib_B_time, grib_B_data,
                obs_time, obs_data,
                stazione_urb, stazione_rur,
                start, end, mode="UHI"):
    """
    Plotta le serie temporali dei dataset TU_ON, TU_OFF e delle osservazioni,
    permettendo di confrontare le simulazioni modellistiche con i dati reali.

    La funzione può essere utilizzata in due modalità:
      - ``mode="UHI"``: rappresenta l'effetto isola di calore urbana (UHI), cioè
        la differenza di temperatura tra stazione urbana e rurale.
      - ``mode="absolute"``: rappresenta le temperature assolute in una singola
        stazione (urbana).

    Parameters
    ----------
    grib_A_time : array-like 
        Asse temporale per il modello TU_ON.
    grib_A_data : array-like 
        Serie temporale del modello TU_ON (°C).
    grib_B_time : array-like
        Asse temporale per il modello TU_OFF.
    grib_B_data : array-like 
        Serie temporale del modello TU_OFF (°C).
    obs_time : array-like
        Asse temporale per le osservazioni.
    obs_data : array-like 
        Serie temporale osservata (°C).
    stazione_urb : str
        Nome della stazione urbana (es. "Bologna idrografico").
    stazione_rur : str
        Nome della stazione rurale (necessaria solo per mode="UHI").
    start : datetime.datetime
        Data e ora di inizio del grafico.
    end : datetime.datetime
        Data e ora di fine del grafico.
    mode : str, opzionale
        Modalità di rappresentazione:
          - ``"UHI"`` (default): grafico della differenza T(urb) - T(rur).
          - ``"absolute"``: grafico delle temperature assolute.

    Returns
    -------
    None
        La funzione non restituisce valori, ma produce un grafico matplotlib.
        Il grafico viene visualizzato a schermo tramite ``plt.show()``.

    Notes
    -----
    - L’asse x viene formattato con tick ogni 3 ore e con etichette in formato ``%H``.
    - La funzione utilizza parametri grafici globali (font-size, dimensioni figura)
      definiti all’inizio dello script.
    - È predisposta per estensioni, ad esempio aggiunta di salvataggio automatico
      delle figure.
    """
    fig, ax = plt.subplots(figsize=(imm_a, imm_b))

    # Serie temporali
    ax.plot(grib_A_time, grib_A_data, label="TU_ON")
    ax.plot(grib_B_time, grib_B_data, label="TU_OFF")
    ax.plot(obs_time, obs_data, linestyle="--", label="Observation")

    # Label assi e titolo
    ax.set_xlabel("Time", fontsize=f_assi)

    if mode == "UHI":
        ax.set_ylabel(f"$\\Delta$T [{unità_di_misura}]", fontsize=f_assi)
        ax.set_title(f"UHI: T({stazione_urb}) - T({stazione_rur})",
                     fontsize=f_title, fontweight="bold")
        output_name_file = f"Immagini/UHI_effect/UHI_effect_{stazione_urb}_vs_{stazione_rur}_d_{start}.png"
    else:  # mode == "absolute"
        ax.set_ylabel(f"T [{unità_di_misura}]", fontsize=f_assi)
        ax.set_title(f"T2m at {stazione_urb}",
                     fontsize=f_title, fontweight="bold")
        output_name_file = f"Immagini/UHI_effect/Temperatura_{stazione_urb}_d_{start}.png"

    # Limiti asse x
    ax.set_xlim(start, end)

    # Formattazione asse x
    ax.xaxis.set_major_locator(mdates.HourLocator(interval=3))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%H"))

    # Stile grafico
    ax.grid(True, linestyle="--", linewidth=0.7, alpha=0.7)
    ax.tick_params(axis="x", labelsize=f_ticks)
    ax.tick_params(axis="y", labelsize=f_ticks)
    ax.legend(title="Dataset", title_fontsize=f_assi,
              fontsize=f_ticks, loc="upper left", bbox_to_anchor=(1.01, 1))
   
    # Salvataggio e visualizzazione
    fig.tight_layout()
    plt.savefig(output_name_file)
    plt.show()
    # Libera memoria
    plt.clf()
    plt.close(fig)
    
# ---------------------------------------------------------------------
# Parametri input/output
# ---------------------------------------------------------------------
directory = 'Data'
data_inizio = '2024-07-29_00+72'

grib_A_file = f'{directory}/{data_inizio}/ecoclimap_TUON_t2m_daily.grb'
grib_B_file = f'{directory}/{data_inizio}/ecoclimap_TUOFF_t2m_daily.grb'
obs_file    = f'{directory}/2024-07-29_12/Staz_158_2024-07-28_2024-07-31.csv'

# Variabili
var_name_in_file = 't2m'
var_bcode_in_obs = 'B12101'
var_name_in_obs  = 't2m'

# Stazioni e periodo di interesse
citta         = 'Bologna'
stazione_urb  = 'Bologna idrografico'
stazione_rur  = 'Castel San Pietro Arpa'
start_date    = "2024-07-29"
end_date      = "2025-07-31"

# ---------------------------------------------------------------------
# Osservazioni
# ---------------------------------------------------------------------
obs_ds = pd.read_csv(obs_file)
obs_ds.rename(columns={
    'Latitude': 'Lat',
    'Longitude': 'Lon',
    var_bcode_in_obs: var_name_in_obs,
    'B01019': 'Stazione',
    'B07030': 'Quota'
}, inplace=True)

# Converto colonna Date in datetime e imposto come indice
obs_ds.loc[:, 'datetime'] = pd.to_datetime(obs_ds['Date'])
obs_ds.set_index('datetime', inplace=True)

# --- Stazione urbana ---
obs_urb = obs_ds[obs_ds['Stazione'] == stazione_urb].copy()
target_lat_urb = obs_urb['Lat'].iloc[0]
target_lon_urb = obs_urb['Lon'].iloc[0]
obs_urb_var_sel = obs_urb[var_name_in_obs][start_date:end_date]

# --- Stazione rurale ---
obs_rur= obs_ds[obs_ds['Stazione'] == stazione_rur].copy()
target_lat_rur = obs_rur['Lat'].iloc[0]
target_lon_rur = obs_rur['Lon'].iloc[0]
obs_rur_var_sel = obs_rur[var_name_in_obs][start_date:end_date]

# Media oraria
obs_urb_var_hourly = obs_urb_var_sel.resample("h").mean()
obs_rur_var_hourly = obs_rur_var_sel.resample("h").mean()
common_index_hourly = obs_urb_var_hourly.index.intersection(obs_rur_var_hourly.index)

# Intersezione comune e conversione a °C
obs_urb_hourly_celsius = obs_urb_var_hourly.loc[common_index_hourly] - 273.15
obs_rur_hourly_celsius = obs_rur_var_hourly.loc[common_index_hourly] - 273.15

# Calcolo UHI osservazioni 
obs_UHI_hourly = obs_urb_hourly_celsius - obs_rur_hourly_celsius

# ---------------------------------------------------------------------
# Dataset modelli: A=TU_ON B=TU_OFF
# ---------------------------------------------------------------------
grib_A_ds = xr.open_dataset(grib_A_file, engine="cfgrib")
grib_B_ds = xr.open_dataset(grib_B_file, engine="cfgrib")

grib_A_var = grib_A_ds[var_name_in_file]
grib_B_var = grib_B_ds[var_name_in_file]

# Urbano
grib_A_urb = grib_A_var.sel(latitude=target_lat_urb, longitude=target_lon_urb, method="nearest") - 273.15
grib_B_urb = grib_B_var.sel(latitude=target_lat_urb, longitude=target_lon_urb, method="nearest") - 273.15

# Rurale
grib_A_rur = grib_A_var.sel(latitude=target_lat_rur, longitude=target_lon_rur, method="nearest") - 273.15
grib_B_rur = grib_B_var.sel(latitude=target_lat_rur, longitude=target_lon_rur, method="nearest") - 273.15

# UHI
grib_A_UHI = grib_A_urb - grib_A_rur
grib_B_UHI = grib_B_urb - grib_B_rur

# ---------------------------------------------------------------------
# Plot 
# ---------------------------------------------------------------------
start = datetime(2024, 7, 29, 12, 0)
end   = datetime(2024, 7, 31, 12, 0)

# UHI effect
plot_series(
    grib_A_urb["valid_time"], grib_A_UHI,
    grib_B_urb["valid_time"], grib_B_UHI,
    common_index_hourly, obs_UHI_hourly,
    stazione_urb, stazione_rur,
    start, end, mode="UHI"
)

# Serie di temperatura urbana (stazione_rur non viene usata ma al momento è comunque necessario passarla nella call)
plot_series(
    grib_A_urb["valid_time"], grib_A_urb,
    grib_B_urb["valid_time"], grib_B_urb,
    common_index_hourly, obs_urb_hourly_celsius,
    stazione_urb, stazione_rur,
    start, end, mode="absolute"
)

