#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
 Ecoclimap-SG Plotting Utilities
============================================================

Description
-----------
Raccolta di funzioni per plottare i dati di Ecoclimap-SG ottenuti da Zonda.  
I dati vengono plottati come punti (centri dei triangoli).  
Per la visualizzazione a triangoli si veda il codice di Zonda su GitHub.

Functions
---------
- mappa_dominant_call : Plotta la n-esima classe dominante sull'Emilia Romagna
- mappa_bologna_dominant_call : Plotta la n-esima classe dominante su Bologna con sotto un'immagine satellitare
- get_dominant_class : Restituisce la n-esima classe dominante in ciascuna cella
- mappa_single_class : Plotta le frazioni di suolo di una singola classe
- mappa_gruppi_classi : Plotta le frazioni di suolo raggruppate per classi

History
-------
- Created     : 2025-07-31 13:54
- Last Mod.   : 2025-09-09 15:43
- Last Check  : 2025-09-09 14:43 -> Tutto funziona correttamente!

Author
------
- lmattavelli@arpae.it
"""
import numpy as np
import xarray as xr
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Patch
from PIL import Image
from mpl_toolkits.axes_grid1 import make_axes_locatable

# ===============================
# Parametri di plotting globali
# ===============================
f_base = 17
f_title = f_base + 2
f_assi = f_base - 2
f_ticks = f_base - 4
imm_a = 12
imm_b = 6
risoluzione = '500m'    # Potrei metterlo come dizionario (Vedi Appendice B1)

def mappa_dominant_call(dominant_class, lat, lon, alpha,
                        bologna_shape, emiliaromagna_shape,
                        colors_hex, labels):
    """
    Plotta la mappa delle classi dominanti di uso del suolo su Emilia Romagna.

    La funzione prende in input la `alpha`-esima classe dominante 
    alpha= -1 -> classe più dominante; alpha= -2 -> seconda classe più dominante; ...) 
    stimata in ciascun punto (centro di triangolo della mesh Ecoclimap-SG) e 
    produce una mappa scatter colorata con i colori e le labels date in input.
    Le geometrie amministrative di Bologna e della regione Emilia Romagna 
    vengono aggiunte come layer vettoriali sopra la mappa. 
    Viene inoltre generata una legenda personalizzata con due colonne.

    Parametri
    ---------
    dominant_class : array-like
        Indici delle classi dominanti da plottare.
    lat, lon : array-like
        Coordinate geografiche dei punti (stessa dimensione di dominant_class).
    alpha : int
        Ordine della classe dominante (-1 = dominante, -2 = seconda, ecc.);
        parametro usato solo per differenziare il nome dei file in output.
    bologna_shape, emiliaromagna_shape  : GeoDataFrame
        Geometrie da plottare come contorni (shapefile importati).
    colors_hex : list
        Lista di colori in formato HEX per le classi ECOCLIMAP-SG.
    labels : list
        Etichette delle classi ECOCLIMAP-SG (usate nella legenda).
    """
    
    projPC = ccrs.PlateCarree()
    extent = [8, 13, 43.5, 45.5]  # estensione geografica della mappa

    # Costruisco colormap categoriale con 33 colori e limiti delle classi
    cmap = ListedColormap(colors_hex, name="eco_sg_33")
    bounds = np.arange(0, 34)
    norm = BoundaryNorm(boundaries=bounds, ncolors=cmap.N)

    # Figura e assi con proiezione geografica
    fig = plt.figure(figsize=(imm_a, imm_b))
    ax = plt.axes(projection=projPC)

    # Scatter plot dei punti con colore in base alla classe dominante
    sc = ax.scatter(
        lon, lat, c=dominant_class,
        cmap=cmap, norm=norm,
        s=0.05,                # punti molto piccoli
        transform=projPC, alpha=0.9
    )

    # Overlay delle geometrie di Bologna e Emilia Romagna
    for geom in bologna_shape.geometry:
        ax.add_geometries([geom], crs=ccrs.PlateCarree(),
                          facecolor='none', edgecolor='black', linewidth=0.5)
    for geom in emiliaromagna_shape.geometry:
        ax.add_geometries([geom], crs=ccrs.PlateCarree(),
                          facecolor='none', edgecolor='black', linewidth=1)

    # Titolo con risoluzione
    ax.set_title(f'Emilia Romagna: dominant classes at {risoluzione}',
                 fontsize=f_title)

    # Legenda personalizzata a 2 colonne con colori e etichette
    patches = [Patch(color=colors_hex[i], label=labels[i]) for i in range(33)]
    legend = ax.legend(
        handles=patches,
        loc='upper left',
        bbox_to_anchor=(1.13, 1.15),
        borderaxespad=0.3,
        title="Legend ECO-SG",
        ncol=2,
        fontsize=f_ticks - 2,
        title_fontsize=f_ticks
    )

    # Impostazioni mappa (extent, coste, confini, griglia)
    ax.set_extent(extent, crs=projPC)
    ax.coastlines(resolution='10m')
    ax.add_feature(cfeature.STATES, edgecolor='gray', linewidth=0.5)
    gl = ax.gridlines(draw_labels=True, linestyle='--', alpha=0.5)
    gl.xlabel_style = {'size': f_ticks, 'color': 'black'}
    gl.ylabel_style = {'size': f_ticks, 'color': 'black'}

    # Salvataggio e visualizzazione
    plt.tight_layout()
    plt.savefig(f'Immagini/Mappa_Classi_3/'
                f'Mappa_Classi_predominanti_n_{alpha}_Italia_res{risoluzione}_v0.png')
    plt.show()
    # Libera memoria
    plt.clf()
    plt.close(fig)

def mappa_bologna_dominant_call(
    dominant_class, lat, lon, alpha, bologna_shape, image_path,
    dim_pallino, intens_pallino, colors_hex, labels
):
    """
    Plotta le classi dominanti sulla città di Bologna, sovrapponendole a un'immagine di sfondo.

    La funzione prende in input la `alpha`-esima classe dominante 
    alpha= -1 -> classe più dominante; alpha= -2 -> seconda classe più dominante; ...) 
    stimata in ciascun punto (centro di triangolo della mesh Ecoclimap-SG) e 
    produce una mappa scatter colorata con i colori e le labels date in input.
    Le geometrie amministrative di Bologna e della regione Emilia Romagna 
    vengono aggiunte come layer vettoriali sopra la mappa. 
    Viene inoltre generata una legenda personalizzata con due colonne.
    Come sfondo viene usata un’immagine georeferenziata (es. satellitare dal 
    sito di Copernicus) fornita in input.
    

    Parametri
    ---------
    dominant_class : array-like
        Indici delle classi dominanti da plottare.
    lat, lon : array-like
        Coordinate geografiche dei punti (stessa dimensione di dominant_class).
    alpha : int
        Ordine della classe dominante (-1 = dominante, -2 = seconda, ecc.);
        parametro usato solo per differenziare il nome dei file in output.
    bologna_shape  : GeoDataFrame
        Geometrie da plottare come contorni (shapefile importati).
     image_path : str
        Path all’immagine da usare come sfondo (es. foto satellitare).
    dim_pallino : float
        Dimensione dei punti scatter.
    intens_pallino : float
        Trasparenza dei punti scatter (0 = trasparente, 1 = opaco).
    colors_hex : list
        Lista di colori in formato HEX per le classi ECOCLIMAP-SG.
    labels : list
        Etichette delle classi ECOCLIMAP-SG (usate nella legenda).
    """
    projPC = ccrs.PlateCarree()
    extent = [11.17, 11.47, 44.35, 44.65]

    # Colormap personalizzata per le classi
    cmap = ListedColormap(colors_hex, name="eco_sg_33")
    bounds = np.arange(0, 34)  # Perchè Ecoclimap-SG ha 33 classi
    norm = BoundaryNorm(boundaries=bounds, ncolors=cmap.N)

    # Figura e assi
    fig = plt.figure(figsize=(imm_a, imm_b))
    ax = plt.axes(projection=projPC)

    # --- Sfondo: immagine (foto satellitare georeferenziata) ---
    img = Image.open(image_path)
    ax.imshow(img, origin='upper', extent=extent, transform=ccrs.PlateCarree(), zorder=0)

    # --- Scatter plot delle classi dominanti ---
    sc = ax.scatter(
        lon, lat, c=dominant_class,
        cmap=cmap, norm=norm,
        s=dim_pallino,
        transform=projPC, alpha=intens_pallino
    )  

    # Contorno della città di Bologna
    for geom in bologna_shape.geometry:
        ax.add_geometries([geom], crs=ccrs.PlateCarree(),
                          facecolor='none', edgecolor='black', linewidth=2)

    # --- Legenda personalizzata (2 colonne) ---
    patches = [Patch(color=colors_hex[i], label=labels[i]) for i in range(33)]
    legend = ax.legend(
        handles=patches,
        loc='upper left',
        bbox_to_anchor=(1.17, 1),
        borderaxespad=0.3,
        title="Legend ECO-SG",
        ncol=2,
        fontsize=f_ticks - 2, 
        title_fontsize=f_ticks
    )

    # Titolo e layer cartografici
    ax.set_title(f'{alpha}° dominant classes', fontsize=f_title)
    ax.set_extent(extent, crs=projPC)
    ax.coastlines(resolution='10m')

    # Griglia geografica con etichette
    gl = ax.gridlines(draw_labels=True, linestyle='--', alpha=0.5)
    gl.xlabel_style = {'size': f_ticks, 'color': 'black'}
    gl.ylabel_style = {'size': f_ticks, 'color': 'black'}

    # Salvataggio e visualizzazione
    plt.tight_layout()
    plt.savefig(
        f'Immagini/Mappa_Classi_3/'
        f'Mappa_Classi_predominanti_n_{alpha}_Bologna_res{risoluzione}_Foto_v1.png'
    )
    plt.show()

    # Libera memoria
    plt.clf()
    plt.close(fig)


def get_dominant_class(var, alpha):
    """
    Restituisce l'`alpha`-esima classe dominante in ciascuna cella.
    
    La funzione ordina le classi per importanza (valore più alto) e 
    seleziona l'`alpha`-esima classe dominante in ciascuna cella a partire da
    una variabile di frazione di uso del suolo (var).


    Parametri
    ---------
    var : xarray.DataArray
        Variabile con dimensione 'nclass_lu' che rappresenta le frazioni
        di suolo per ogni cella.
    alpha : int
        Ordine della classe dominante da estrarre (-1 = massimo, -2 = secondo, ...).

    Ritorna
    -------
    dominant_class : xarray.DataArray
        Indici delle classi dominanti per cella, con maschera sulle celle 
        senza valori > 0.
    """
    # Mask dei valori nulli o <= 0
    var_masked = var.where(var > 0)  

    # Converto in array numpy, sostituendo i NaN con -inf
    # in modo che non vengano selezionati come valori massimi
    var_np = var_masked.values
    var_np = np.where(np.isnan(var_np), -np.inf, var_np)

    # Ordino i valori lungo l'asse delle classi
    sorted_indices = np.argsort(var_np, axis=0)

    # Indice corrispondente all'alpha-esimo massimo
    alpha_idx = -alpha   # -1 = massimo, -2 = secondo massimo, ecc.
    alpha_max_indices = sorted_indices[alpha_idx, :]

    # Creo DataArray coerente con xarray
    dominant_class = xr.DataArray(
        alpha_max_indices,
        dims=['cell'],
        coords={'cell': var['cell']},
        name=f'dominant_class_alpha{alpha}',
        attrs={'description': f'Classe alpha={alpha} dominante'}
    )

    # Maschero le celle dove nessuna classe ha valore > 0
    valid_cells = (var > 0).any(dim='nclass_lu')
    dominant_class = dominant_class.where(valid_cells)

    return dominant_class


def mappa_single_class(var_i, lat, lon, labels_EOCLIMAP_SG, i):
    """
    Plotta la mappa della frazione di suolo per una singola classe (di ECOCLIMAP-SG).

    La funzione visualizza la distribuzione spaziale di una classe (indice `i`)
    come scatter plot colorato, con legenda numerica (colorbar). I valori
    rappresentano la frazione di suolo coperta da quella classe in ciascun punto.

    Parametri
    ---------
    var_i : array-like
        Frazione di suolo della classe `i` per ogni punto (valori 0–1).
    lat, lon : array-like
        Coordinate geografiche dei punti (stessa dimensione di var_i).
    labels_EOCLIMAP_SG : list of str
        Lista delle etichette corrispondenti alle classi ECOCLIMAP-SG.
    i : int
        Indice della classe da plottare (usato anche per il titolo e salvataggio).
    """
    projPC = ccrs.PlateCarree()
    extent = [8, 13, 43.5, 45.2]  # estensione geografica della mappa
    cmap = 'viridis'

    # Figura e assi con proiezione geografica
    fig = plt.figure(figsize=(10, 8))
    ax = plt.axes(projection=projPC)

    # Scatter plot con colorbar forzata nell’intervallo [0, 1]
    sc = ax.scatter(
        lon, lat, c=var_i,
        cmap=cmap, s=2,
        transform=projPC, alpha=0.9,
        vmin=0, vmax=1
    )

    # Aggiungo colorbar della stessa altezza della mappa
    divider = make_axes_locatable(ax)
    cax = divider.append_axes("right", size="4%", pad=0.8, axes_class=plt.Axes)
    cbar = plt.colorbar(sc, cax=cax)
    cbar.ax.tick_params(labelsize=f_ticks - 2)
    cbar.set_label('Land use fraction', fontsize=f_ticks)

    # Titolo con nome della classe
    classe_i = labels_EOCLIMAP_SG[i]
    ax.set_title(f'Class {classe_i} at {risoluzione}', fontsize=f_title)

    # Layer cartografici
    ax.set_extent(extent, crs=projPC)
    ax.coastlines(resolution='10m')
    ax.add_feature(cfeature.STATES, edgecolor='gray', linewidth=0.5)
    gl = ax.gridlines(draw_labels=True, linestyle='--', alpha=0.5)
    gl.xlabel_style = {'size': f_ticks, 'color': 'black'}
    gl.ylabel_style = {'size': f_ticks, 'color': 'black'}

    # Salvataggio e visualizzazione
    plt.tight_layout()
    plt.savefig(f'Immagini/Mappa_Classi_3/'
                f'Mappa_frazione_suolo_Classe_{i}_res{risoluzione}_v0.png')
    plt.show()

    # Libera memoria per evitare accumulo di figure aperte
    plt.clf()
    plt.close(fig)

    plt.close(fig)

def mappa_gruppi_classi(gruppi_classi, var, lon, lat):
    """
    Plotta mappe della frazione di suolo per gruppi di classi (di ECOCLIMAP-SG).

    La funzione visualizza la distribuzione spaziale di un gruppo di classi
    (gruppi_classi) come scatter plot colorato, con legenda numerica (colorbar). 
    I valori rappresentano la somma della frazione di suolo coperta da tutte le 
    classi del gruppo in ciascun punto.
    Se in una cella la somma è nulla, quella cella viene mascherata. 

    Parametri
    ---------
    gruppi_classi : dict
        Dizionario {nome_gruppo: [lista indici classi]}.
        Es. {"Compact rise": [23, 24, 25], "Industry": [30, 32]}.
    var : xarray.DataArray
        Variabile con dimensione 'nclass_lu' che contiene le frazioni di suolo.
    lon, lat : array-like
        Coordinate geografiche dei punti (stessa dimensione spaziale di var).
    """
    projPC = ccrs.PlateCarree()
    extent = [8, 13, 43.5, 45.2]
    cmap = 'viridis'

    for nome_gruppo, classi in gruppi_classi.items():
        # Calcolo la somma delle classi del gruppo
        var_group = var.isel(nclass_lu=classi).sum(dim="nclass_lu")
        var_group = var_group.where(var_group > 0)

        # Se non ci sono valori > 0 → salto il gruppo
        if var_group.max().item() == 0 or np.isnan(var_group).all():
            continue

        # Figura e assi con proiezione geografica
        fig = plt.figure(figsize=(imm_a, imm_b))
        ax = plt.axes(projection=projPC)

        # Scatter plot dei punti con valori di frazione
        sc = ax.scatter(
            lon, lat, c=var_group,
            cmap=cmap, s=2,
            transform=projPC, alpha=0.9,
            vmin=0, vmax=1
        )

        # Aggiungo colorbar della stessa altezza della mappa
        divider = make_axes_locatable(ax)
        cax = divider.append_axes("right", size="4%", pad=1, axes_class=plt.Axes)  
        cbar = plt.colorbar(sc, cax=cax)
        cbar.set_label('Land use fraction', fontsize=f_ticks)

        # Titolo e layer cartografici
        ax.set_title(f'{nome_gruppo}', fontsize=f_title)
        ax.set_extent(extent, crs=projPC)
        ax.coastlines(resolution='10m')
        ax.add_feature(cfeature.STATES, edgecolor='gray', linewidth=0.5)

        # Griglia con etichette
        gl = ax.gridlines(draw_labels=True, linestyle='--', alpha=0.5)
        gl.xlabel_style = {'size': f_ticks, 'color': 'black'}
        gl.ylabel_style = {'size': f_ticks, 'color': 'black'}

        # Salvataggio e visualizzazione
        plt.tight_layout()
        plt.savefig(
            f"Immagini/Mappa_Classi_3/"
            f"Mappa_frazione_suolo_gruppo_{nome_gruppo.replace(' ', '_')}_res500m_v0.png"
        )
        plt.show()
        
        # Libera memoria
        plt.clf()
        plt.close(fig)

"""
Appendice

A) Vecchie modifiche del codice che potrebbero tornare utili

--- 1) Definire una colormap discretizzata a partire da una continua
    ###
    # Se voglio usare solo una colormap
    colors = plt.cm.tab20b(np.linspace(0, 1, 33)) 
    # Se ne voglio usare più di una
    colors = plt.cm.tab20c(np.linspace(0, 1, 20)).tolist() + plt.cm.tab20b(np.linspace(0, 1, 13)).tolist() 
    cmap = ListedColormap(colors)
    ###
    
--- 2)
    
B) Risposte ad alcune questioni da sistemare
    
--- 1) Gestione delle variabili globali di configurazione per il plotting
    
    La situazione attuale (parametri globali) è poco flessibile, perchè le 
    funzioni dipendono da variabili esterne.
    
    La soluzione migliore sarebbe quella di creare un dizionario con tutti
    i parametri. 
    Esempio:
    ###
    # Inserisco all'inizio il dizionario  
    plot_config = {
    "f_base": 17,
    "f_title": 19,
    "f_assi": 15,
    "f_ticks": 13,
    "imm_a": 12,
    "imm_b": 6,
    "risoluzione": "500m"
    }
    # E sostituisco nelle funzioni in questo modo
    fig = plt.figure(figsize=(plot_config["imm_a"], plot_config["imm_b"]))
    ax.set_title(f'Class {labels_EOCLIMAP_SG[i]} at {plot_config["risoluzione"]}',
             fontsize=plot_config["f_title"])
    ###
    
--- 2)
    
Fine del codice
"""

