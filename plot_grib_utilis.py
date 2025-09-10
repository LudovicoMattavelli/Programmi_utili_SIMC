#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
 Grib Plotting Utilities
============================================================

Description
-----------
Raccolta di funzioni per plottare i dati grib.

Functions
---------
- plot_map_model
- plot_point_model : Plotta la serie temporale di una variabile singola (ad un solo livello).
- get_dominant_class : Restituisce la n-esima classe dominante in ciascuna cella
- mappa_single_class : Plotta le frazioni di suolo di una singola classe
- mappa_gruppi_classi : Plotta le frazioni di suolo raggruppate per classi

History
-------
- Created     : 2025-07-23 13:54
- Last Mod.   : 2025-09-09 15:43
- Last Check  : 2025-09-09 14:43 -> Tutto funziona correttamente!

Author
------
- lmattavelli@arpae.it

Todo
-----
Sistemo i commenti

"""
import xarray as xr
import matplotlib.pyplot as plt
import datetime
import matplotlib.dates as mdates
import pandas as pd
import cartopy.crs as ccrs

# Lista parametri per le dimensioni del grafico
f_base = 19
f_title = f_base + 2
f_assi = f_base - 2
f_ticks = f_base - 4
imm_a = 12
imm_b = 6

def plot_map_model(grib_file, var_name_in_file, var_name, unità_di_misura,
                   extent, cmap="coolwarm_r"):
    """
    TO CHECK!
    Questa funzione grafica la distribuzione spaziale di una variabile 
    contenuta in un file grib, limitatamente ad una certa estensione geografica.

    Parameters
    ----------
    grib_file : str
        Nome del file grib (del modello).
    var_name_in_file : str
        Nome con cui la variabile viene chiamata nel file grib.
    var_name : str
        Nome della variabile con cui voglio sia chiamata nel plot.
    unità_di_misura : str
        Unità di misura usata nel grafico.
    extent : list[float]
        Estensione geografica [lon_min, lon_max, lat_min, lat_max].
    cmap : str, opzionale
        Colormap usata per il plot (default "coolwarm_r").

    Returns
    -------
    None.

    """
    # Apro il dataset e seleziono la variabile
    model_ds = xr.open_dataset(grib_file, engine="cfgrib") # Se fail qui, vedi Appendice A1
    model_var = model_ds[var_name_in_file]

    # Proiezione e figura
    projPC = ccrs.PlateCarree()
    fig = plt.figure(figsize=(imm_a, imm_b))
    ax = plt.axes(projection=projPC)
    ax.set_extent(extent, crs=projPC)

    # Plot della variabile
    plot = model_var.plot(
        ax=ax,
        cmap=cmap,
        transform=projPC,
        cbar_kwargs={
            "shrink": 0.6,
            "label": f"{var_name} [{unità_di_misura}]"
        }
    )

    # Personalizzazione grafico
    ax.set_title(f"{var_name}", fontsize=f_title, fontweight="bold")
    ax.coastlines(resolution="10m")
    ax.gridlines(draw_labels=True, linestyle="--", alpha=0.5)

    fig.tight_layout()
    plt.show()

def plot_point_model(grib_file,var_name_in_file,var_name, level,unità_di_misura, target_lat,target_lon,start_date,end_date):
    """
    Questa funzione grafica la serie temporale dei valori di una variabile di un
    file grib ad un certo livello in un determinato punto griglia durante un 
    periodo di tempo definito.
    

    Parameters
    ----------
    grib_file : str
        Nome del file grib (del modello).
    var_name_in_model : str
        Nome con cui la variabile viene chiamata nel file grib.
    level : str
        Livello della variabile (al momento serve solo per il titolo del plot).
    obs_file : str
        Nome del file csv della stazione.
    var_name_in_obs : str
        B-code (o nome della colonna) della variabile analizzata.
    var_name: str
        Nome della variabile con cui voglio sia chiamata nel plot.
    unità_di_misura : str
        Unità di misura usata (deve essere concorde nei due dataset, altrimenti
            bisogna apportare una conversione nel codice).
    target_lat, target_lon : str
        latitudine e longitudine del punto d'interesse.
    start_date,end_date : str
        Inizio e fine del periodo d'interesse.

    Returns
    -------
    None.

    """
    # Apro il dataset, seleziono la variabile e seleziono punto grafico e periodo d'interesse
    grib_ds = xr.open_dataset(grib_file, engine="cfgrib")
    grib_var = grib_ds[var_name_in_file]
    grib_var_point = grib_var.sel(latitude=target_lat, longitude=target_lon, method="nearest")
    grib_var_point_sel = grib_var_point.sel(time=slice(start_date, end_date))
    
    # Faccio grafico
    fig, ax = plt.subplots(figsize=(imm_a, imm_b))   
    ax.plot(grib_var_point_sel.time, grib_var_point_sel, label=f"{var_name}")   
    ax.set_xlabel("Time", fontsize=f_assi)
    ax.set_ylabel(f"{var_name} [{unità_di_misura}]", fontsize=f_assi)
    ax.set_title("f{var_name} at level: {level} \n at Lat:{target_lat} Lon:{target_lon}", fontsize=f_title, fontweight='bold')
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
    ax.grid(True, which='both', axis='both', linestyle='--', linewidth=0.7, alpha=0.7)
    ax.tick_params(axis='x', labelsize=f_ticks)
    ax.tick_params(axis='y', labelsize=f_ticks)
    ax.legend(title="Profondità [m]", title_fontsize=f_assi, fontsize=f_ticks, loc='upper left', bbox_to_anchor=(1.01, 1))
    fig.tight_layout()
    #plt.savefig("Suolo/Immagini/SoilMoisture_diverseprof_31g.png")
    plt.show()
    
def plot_point_model_conf_with_obs(model_file,var_name_in_model, level,obs_file,var_name_in_obs,var_name, unità_di_misura, target_lat,target_lon,start_date,end_date):
    """
    Questa funzione plotta i valori del modello in un determinato punto griglia 
    in un certo periodo di una varaibile ad un certo livello e lo confronta con
    le osservazioni con 2 grafici: le serie temporali dei due dataset e la 
    serie temporale delle differenze.
    

    Parameters
    ----------
    model_file : str
        Nome del file grib del modello.
    var_name_in_model : str
        Nome con cui la variabile viene chiamata nel file grib.
    level : str
        Livello della variabile (al momento serve solo per il titolo del plot).
    obs_file : str
        Nome del file csv della stazione.
    var_name_in_obs : str
        B-code (o nome della colonna) della variabile analizzata.
    var_name: str
        Nome della variabile con cui voglio sia chiamata nel plot.
    unità_di_misura : str
        Unità di misura usata (deve essere concorde nei due dataset, altrimenti
            bisogna apportare una conversione nel codice).
    target_lat, target_lon : str
        latitudine e longitudine del punto d'interesse.
    start_date,end_date : str
        Inizio e fine del periodo d'interesse.


    Returns
    -------
    None.

    """
    # Apro il dataset, seleziono la variabile e seleziono punto grafico e periodo d'interesse
    model_ds = xr.open_dataset(model_file, engine="cfgrib")
    model_var = model_ds[var_name_in_model]
    model_var_point = model_var.sel(latitude=target_lat, longitude=target_lon, method="nearest")    
    model_var_point = model_var_point.to_series()                              # Converto i dati del modello da xarray a pandas Series
    model_var_point.index = model_var_point.index + pd.Timedelta(hours=12)     # Sistemo le date dei files grib 
    model_var_point_sel = model_var_point[start_date:end_date]
    obs_ds = pd.read_csv(obs_file) 
    tol = 0.00001 
    obs_point = obs_ds[
        (obs_ds['Latitude'].sub(target_lat).abs() < tol) &
        (obs_ds['Longitude'].sub(target_lon).abs() < tol)
    ]
    obs_point['datetime'] = pd.to_datetime(obs_ds['Date'])                     # Converto la colonna 'Date' in datetime per usarla come indice temporale
    obs_point.set_index('datetime', inplace=True)
    obs_var_point = obs_point[var_name_in_obs]
    obs_var_point_time = obs_var_point[obs_var_point.index.indexer_at_time('12:00')]  # Seleziono solo i valori alle 12:00 
    obs_var_point_sel = obs_var_point_time[start_date:end_date]
    # Calcolo le differenze nei giorni comuni
    common_index = model_var_point_sel.index.intersection(obs_var_point_sel.index)
    model_var_point_sel_common = model_var_point_sel.loc[common_index]
    obs_var_point_sel_common = obs_var_point_sel.loc[common_index]
    difference=model_var_point_sel_common-obs_var_point_sel_common
    
    #--------------------------------------------------------------------------
    # Primo grafico 
    fig, ax1=plt.subplots(figsize=(imm_a, imm_b))
    ax1.plot(model_var_point_sel.index, model_var_point_sel, linestyle='-', marker='o' , label=f"{var_name} Modello")
    ax1.plot(obs_var_point_sel.index, obs_var_point_sel,linestyle='--', marker='x',  label=f"{var_name} Stazione ")
    ax1.set_title(f"Model vs Obs of {var_name} at level:{level} \n at Lat:{target_lat} Lon:{target_lon}", fontsize=f_title, fontweight='bold')
    ax1.set_xlabel("Time", fontsize=f_assi)
    ax1.set_ylabel(f"{var_name} [{unità_di_misura}]", fontsize=f_assi)
    # Formattazione asse x
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
    ax1.grid(True, which='both', axis='both', linestyle='--', linewidth=0.7, alpha=0.7)
    # Ticks
    ax1.tick_params(axis='x', labelsize=f_ticks)
    ax1.tick_params(axis='y', labelsize=f_ticks)
    ax1.legend(title_fontsize=f_assi, fontsize=f_ticks, loc='upper left')
    plt.tight_layout()
   #plt.savefig("Confronto/Immagini/Confronto_S7_conpt.png")
    plt.show()
    
    #--------------------------------------------------------------------------
    # Secondo grafico: Grafico differenze
    fig, ax2 = plt.subplots(figsize=(imm_a, imm_b))
    pos_diff = difference[difference >= 0]
    neg_diff = difference[difference < 0]
    # Barre blu per differenze positive
    ax2.vlines(pos_diff.index, 0, pos_diff, color='red', linewidth=7, label='Sovrastima') # era 3.5
    # Barre rosse per differenze negative
    ax2.vlines(neg_diff.index, 0, neg_diff, color='dodgerblue', linewidth=7, label='Sottostima')
    # Etichette e titoli
    fig.suptitle("Differenze tra la T2M del modello e della stazione", fontsize=f_title, fontweight='bold')
    ax2.set_ylabel("T2M_Icon2I - T2M_obs [°C]", fontsize=f_assi)
    ax2.set_xlabel("Data", fontsize=f_assi)
    ax2.legend( title_fontsize=f_assi, fontsize=f_ticks, loc='upper left')
    ax2.tick_params(axis='y', labelsize=f_ticks)
    ax2.tick_params(axis='x', labelsize=f_ticks)
    ax2.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
    # Griglia e layout
    ax2.grid(axis='y', linestyle='-', linewidth=1)
    plt.tight_layout()
    #plt.savefig("Confronto/Immagini/Confronto_S7_Differenze.png")
    plt.show()

    

def plot_point_model_soil(model_file,var_name_in_file,var_name,target_lat,target_lon,start_date,end_date):
    """
    Questa funzione plotta i valori del modello in un determinato punto griglia 
    in un certo periodo della temperatura (t_so) o dell'umidità (w_so) del
    suolo a diverse profondità.

    Parameters
    ----------
    var_file : str
        Nome del file grib.
    var_name_in_file : str
        Nome della variabile d'interesse all'interno del file grib ('sot' o 'unkown').
    var_name: str
        Nome della variabile riconosciuto dal codice (al momento scegliere tra 't_so' e 'w_so').
    target_lat, target_lon : double
        latitudine e longitudine del punto d'interesse.
    start_date,end_date : double
        Inizio e fine del periodo d'interesse.

    Returns
    -------
    None.

    """
    # Apro il dataset, seleziono la variabile e seleziono punto grafico e periodo d'interesse
    model_var_ds = xr.open_dataset(model_file, engine="cfgrib")
    model_var = model_var_ds[var_name_in_file]
    var_point = model_var.sel(latitude=target_lat, longitude=target_lon, method="nearest")
    var_point_sel = var_point.sel(time=slice(start_date, end_date))
    
    # Faccio grafico
    fig, ax = plt.subplots(figsize=(imm_a, imm_b))   
    # Plotto tutte le profondità inferiori a max_depth per t_so oppure per w_so
    if var_name=='t_so':
        for depth in var_point_sel.depthBelowLand:
            var_point_C=var_point_sel - 273.15  # Trasformo da K in °C
            ax.plot(var_point_C.time, var_point_C.sel(depthBelowLand=depth), label=f"{depth.values:.2f} m") 
            unità_di_misura = '°C'
    else: # per w_so
        flag_0 = True # Flag per evitare di dividere per 0
        max_depth= 8 
        selected_depths = var_point_sel.depthBelowLandLayer.where(var_point_sel.depthBelowLandLayer <= max_depth, drop=True)
        for depth in selected_depths:
            if flag_0 == True:
                flag_0 = False
                continue
            max_depth= 8
            curva = var_point_sel.sel(depthBelowLandLayer=depth) / depth    # Rendo adimensionale (TODO: lo strato con depth=0 noon dovrei considerarlo)
            ax.plot(var_point_sel.time, curva, label=f"{depth.values:.2f} m")
            unità_di_misura = r'$kg$ $m^{-3}$'
    # Linea verticale per indicare una data precisa
    #data_focus= datetime.datetime(2025, 7, 18, 12)
    #ax2.axvline(x=data_focus,color='black',linestyle='--',linewidth=2.5,alpha=0.6,label=f'Day: {data_focus}')

    # Etichette assi e titolo
    ax.set_xlabel("Time", fontsize=f_assi)
    ax.set_ylabel(f"{var_name} [{unità_di_misura}]", fontsize=f_assi)
    ax.set_title(f"{var_name} at different depths \n at Lat:{target_lat} Lon:{target_lon}", fontsize=f_title, fontweight='bold')

    # Formattazione asse x
    ax.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))                                                         #ax.xaxis.set_major_locator(mdates.DayLocator(interval=5))       #Opzione se voglio le date sull'asse ogni tot giorni

    # Griglia su entrambi gli assi
    ax.grid(True, which='both', axis='both', linestyle='--', linewidth=0.7, alpha=0.7)

    # Ticks
    ax.tick_params(axis='x', labelsize=f_ticks)
    ax.tick_params(axis='y', labelsize=f_ticks)
    ax.legend(title="Profondità [m]", title_fontsize=f_assi, fontsize=f_ticks, loc='upper left', bbox_to_anchor=(1.01, 1))

    fig.tight_layout()
    #plt.savefig("Suolo/Immagini/SoilMoisture_diverseprof_31g.png")
    plt.show()
    
def plot_point_model_conf_with_obs_and_pt(model_file,var_name_in_model, level,obs_file,var_name_in_obs,var_name, unità_di_misura, pt_model_file, pt_obs_file, target_lat,target_lon,start_date,end_date):
    """
    Questa funzione plotta i valori del modello in un determinato punto griglia 
    in un certo periodo di una varaibile ad un certo livello e lo confronta con
    le osservazioni con 2 grafici: le serie temporali dei due dataset e la 
    serie temporale delle differenze.
    Inoltre aggiunge ad entrambi i grafici la precipitazione cumulata prevista 
    dal modello e osservata in 24h.
    

    Parameters
    ----------
    model_file : str
        Nome del file grib del modello.
    var_name_in_model : str
        Nome con cui la variabile viene chiamata nel file grib.
    level : str
        Livello della variabile (al momento serve solo per il titolo del plot).
    obs_file : str
        Nome del file csv della stazione.
    var_name_in_obs : str
        B-code (o nome della colonna) della variabile analizzata.
    var_name: str
        Nome della variabile con cui voglio sia chiamata nel plot.
    unità_di_misura : str
        Unità di misura usata (deve essere concorde nei due dataset, altrimenti
    pt_model_file:str
        Nome del file grib con la tp comulata del modello.
    pt_obs_file: str
        Nome del file csv con la tp cumulata delle obs.
            bisogna apportare una conversione nel codice).
    target_lat, target_lon : str
        latitudine e longitudine del punto d'interesse.
    start_date,end_date : str
        Inizio e fine del periodo d'interesse.


    Returns
    -------
    None.

    """
    # Parametri fondamentali
    pt_name_in_model='tp'
    pt_name_in_obs='B13011'
    
    # Apro il dataset, seleziono la variabile e seleziono punto grafico e periodo d'interesse
    model_ds = xr.open_dataset(model_file, engine="cfgrib")
    model_var = model_ds[var_name_in_model]
    model_var_point = model_var.sel(latitude=target_lat, longitude=target_lon, method="nearest")    
    model_var_point = model_var_point.to_series()                              # Converto i dati del modello da xarray a pandas Series
    model_var_point_sel = model_var_point[start_date: end_date]
    model_var_point_sel.index = model_var_point_sel.index + pd.Timedelta(hours=12)     # Sistemo le date dei files grib 
    obs_ds = pd.read_csv(obs_file) 
    tol = 0.00001 
    obs_point = obs_ds[
        (obs_ds['Latitude'].sub(target_lat).abs() < tol) &
        (obs_ds['Longitude'].sub(target_lon).abs() < tol)
    ]
    obs_point['datetime'] = pd.to_datetime(obs_ds['Date'])                     # Converto la colonna 'Date' in datetime per usarla come indice temporale
    obs_point.set_index('datetime', inplace=True)
    obs_var_point = obs_point[var_name_in_obs]
    obs_var_point_time = obs_var_point[obs_var_point.index.indexer_at_time('12:00')]  # Seleziono solo i valori alle 12:00 
    obs_var_point_sel = obs_var_point_time[start_date:end_date]
    # Calcolo le differenze nei giorni comuni
    common_index = model_var_point_sel.index.intersection(obs_var_point_sel.index)
    model_var_point_sel_common = model_var_point_sel.loc[common_index]
    obs_var_point_sel_common = obs_var_point_sel.loc[common_index]
    difference=model_var_point_sel_common-obs_var_point_sel_common
    
    # Aggiunta della precipitazione
    model2 = xr.open_dataset(pt_model_file, engine="cfgrib")
    model2_var = model2[pt_name_in_model]  
    model2_var_point_x = model2_var.sel(latitude=target_lat, longitude=target_lon, method="nearest")
    model2_var_point_model = model2_var_point_x.to_series()
    model2_var_point_model_sel = model2_var_point_model[start_date:end_date]
    model2_var_point_model_sel.index = model2_var_point_model_sel.index - pd.Timedelta(hours=4) #dovrebbe essere +24 (ma lo faccio così per renderlo più visibile da un punto di vista grafico)
    obs2_ds = pd.read_csv(pt_obs_file)
    # Seleziono la stazione reale corrispondente alla lat/lon indicata con una piccola tolleranza
    tol = 0.00001 #forse uno 0 in meno
    obs2_point = obs2_ds[
        (obs2_ds['Latitude'].sub(target_lat).abs() < tol) &
        (obs2_ds['Longitude'].sub(target_lon).abs() < tol)
    ]
    obs2_point['datetime'] = pd.to_datetime(obs2_point['Date'])
    obs2_point.set_index('datetime', inplace=True)
    obs2_var_point= obs2_point[pt_name_in_obs]
    obs2_var_point_sel = obs2_var_point[obs2_var_point.index.hour == 00]

    # Sistemo le date dei files grib 
    obs2_var_point_sel.index =obs2_var_point_sel.index - pd.Timedelta(hours=20)
    model_var_point_sel.index =model_var_point_sel.index - pd.Timedelta(hours=12)
    obs_var_point_sel.index =obs_var_point_sel.index - pd.Timedelta(hours=12)
    ### GRAFICI ------------------------------------------------------
    model_C = model_var_point_sel - 273.15
    station_C = obs_var_point_sel - 273.15
    ## Primo grafico --------------------------------------------------------------
    fig, ax1=plt.subplots(figsize=(imm_a, imm_b))
    ax2 = ax1.twinx()
    ax1.plot(model_C.index, model_C, linestyle='-', marker='o' , label="T2M Modello")
    ax1.plot(station_C.index, station_C,linestyle='--', marker='x',  label="T2M Stazione ")
    ax2.bar(model2_var_point_model_sel.index,model2_var_point_model_sel.values,width=0.4,color='dodgerblue',alpha=0.5,label='Pt Modello')
    ax2.bar(obs2_var_point_sel.index,obs2_var_point_sel.values,width=0.4,color='orange',alpha=0.5,label='Pt Stazione')
    #ax1.axvline(x=datetime.datetime(2025, 6, 11, 12), color='red', linestyle='--', linewidth=1.5, label='11 Giugno')
    ax2.axvline(x=datetime.datetime(2025, 6, 11, 0),   color='black', linestyle='--',linewidth=2.5, alpha = 0.7,label='Re-inizializzazione')
    #ax1.axvline(x=datetime.datetime(2025, 7, 6, 0),   color='red', linestyle='--',linewidth=2.5, alpha = 0.7,label='Re-ini IFS')
    fig.suptitle("Analisi T2M alle 12:00 e pt cumulata giornaliera", fontsize=f_title, fontweight='bold')
    ax1.set_ylabel("T2M [°C]",fontsize=f_assi)
    ax1.set_xlabel("Data",fontsize=f_assi)
    ax2.set_ylabel(r"Pt cumulata in 24h [$kg$ $m^{-2}$]",color='blue',fontsize=f_assi)
    # Unisci le etichette da entrambi gli assi
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, fontsize=f_ticks , loc='upper left')
    ax1.grid(axis='y', linestyle='-', linewidth=1)
    #ax2.grid(color='dodgerblue',axis='y', linestyle='--', linewidth=1)
    ax2.tick_params(axis="y", labelcolor='blue',labelsize=f_ticks)
    ax1.tick_params(axis='y', labelsize=f_ticks)
    ax1.tick_params(axis='x', labelsize=f_ticks)
    ax1.set_xlim([datetime.datetime(2025, 5, 1,0), datetime.datetime(2025, 7, 14,0)])
    ax1.xaxis.set_major_locator(mdates.DayLocator(interval=15))
    ax1.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))
    plt.tight_layout()
    #plt.savefig("Confronto/Immagini/Confronto_S7_conpt.png")
    plt.show()
    
    #Secondo grafico:
    difference.index = difference.index - pd.Timedelta(hours=12)

    fig, ax3 = plt.subplots(figsize=(imm_a, imm_b))
    ax4 = ax3.twinx()
    pos_diff = difference[difference >= 0]
    neg_diff = difference[difference < 0]
    ax3.vlines(pos_diff.index, 0, pos_diff, color='red', linewidth=7, label='Sovrastima') # era 3.5
    ax3.vlines(neg_diff.index, 0, neg_diff, color='dodgerblue', linewidth=7, label='Sottostima')
    ax4.bar( model2_var_point_model_sel.index,    model2_var_point_model_sel.values,    width=0.2,    color='dodgerblue',    alpha=0.3,    label='Pt modello')
    ax3.axvline(x=datetime.datetime(2025, 6, 11, 0),   color='black', linestyle='--',linewidth=2.5, alpha = 0.7,label='Re-inizializzazione')
    #ax3.axvline(x=datetime.datetime(2025, 7, 6, 0),   color='red', linestyle='--',linewidth=2.5, alpha = 0.7,label='Re-ini IFS')
    # Etichette e titoli
    fig.suptitle("Differenze tra la T2M del modello e della stazione", fontsize=f_title, fontweight='bold')
    ax3.set_ylabel("T2M_Icon2I - T2M_obs [°C]", fontsize=f_assi)
    ax3.set_xlabel("Data", fontsize=f_assi)
    ax3.xaxis.set_major_locator(mdates.DayLocator(interval=15))
    ax3.set_xlim([datetime.datetime(2025, 5, 1,0), datetime.datetime(2025, 7, 14,0)])
    ax4.set_ylabel("Precipitazione cumulata (kg m$^{-2}$)", color='dodgerblue', fontsize=14)

    # Legenda combinata
    lines3, labels3 = ax3.get_legend_handles_labels()
    lines4, labels4 = ax4.get_legend_handles_labels()
    ax3.legend(lines3 + lines4, labels3 + labels4, fontsize=12, loc='lower right')
    ax3.tick_params(axis='y', labelsize=f_ticks)
    ax3.tick_params(axis='x', labelsize=f_ticks)
    ax3.xaxis.set_major_formatter(mdates.DateFormatter('%m-%d'))

    # Griglia e layout
    ax3.grid(axis='y', linestyle='-', linewidth=1)
    plt.tight_layout()
    #plt.savefig("Confronto/Immagini/Confronto_S7_Differenze.png")
    plt.show()
    
"""
Appendice
A) --------- Old code that could be useful
1) --------- Se scarico file grib con diversi tipi di step o livelli
    # In questo caso devo specificare che tipi voglio filtrare
    model_ecoclimap_surface_ds = xr.open_dataset(model_file, engine="cfgrib",filter_by_keys={'stepType': 'instant', 'typeOfLevel': 'surface'})
    # Listo le variabili presenti
    print("Variabili di superficie:")
    print(list(model_ecoclimap_surface_ds.data_vars))
    

"""
    
