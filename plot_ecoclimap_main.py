#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
============================================================
 Ecoclimap-SG Main Plotting Script
============================================================

Description
-----------
Script principale per caricare i dati Zonda (Ecoclimap-SG), 
estrarre le classi dominanti e le frazioni di suolo, 
e generare mappe: Emilia Romagna, Bologna, singole classi e gruppi di classi.

Per funzionare questo codice deve essere nella stess cartella di:
    - una cartella contendente il file di parametri esterni per ICON (ottenuti 
      da Zonda ma forse anche da extpar)
    - una cartella "Mappe" contenente: gli shape files dei comuni e regioni 
      italiane; un'immagine satellitare del comune di Bologna
    - una cartella "Immagini/Mappa_Classi_3" per salvare i plot (definiti nel 
      file delle funzioni)

Features
--------
- Caricamento dataset NetCDF
- Selezione classi dominanti con get_dominant_class()
- Mappe della città di Bologna con sfondo satellitare
- Mappe di gruppi di classi
- Mappe di singole classi

History
-------
- Created     : 2025-07-29 15:11:32
- Last Mod.   : 2025-09-09 16:56:44
- Last Check  : 2025-09-09 16:56:44 -> Tutto funziona correttamente!

TODO: Sistemo Appendice!

Author
------
lmattavelli@arpae.it
"""

import ast
import numpy as np
import xarray as xr
import geopandas as gpd
from funzioniZonda_d250731 import (
    mappa_dominant_call, 
    mappa_bologna_dominant_call, 
    get_dominant_class, 
    mappa_single_class, 
    mappa_gruppi_classi
)

# ===============================
# Caricamento dati Zonda
# ===============================
directory='zonda_output_500m_normal'
name= 'icon_grid_0001_R19B08_mch'
grib_file = f'{directory}/{name}_DOM01_external_parameter.nc'

ds = xr.open_dataset(grib_file)
var = ds['LU_CLASS_FRACTION']  # [nclass_lu, lat, lon]
lat = ds['lat']
lon = ds['lon']

# ===============================
# Caricamento geometrie
# ===============================
comuni = gpd.read_file('Mappe/Com01012025_WGS84.shp')
bologna_shape = comuni[comuni['COMUNE'] == 'Bologna']
bologna_shape = bologna_shape.to_crs(epsg=4326)

regioni = gpd.read_file('Mappe/Reg01012025_WGS84.shp')
emiliaromagna_shape = regioni[regioni['DEN_REG'] == 'Emilia-Romagna']
emiliaromagna_shape = emiliaromagna_shape.to_crs(epsg=4326)

# ===============================
# Colori e etichette
# ===============================

colors_hex = [
    "#043c93","#01469d","#52c0e4","#b9655c","#697a8d",  "#ffffff","#37e67d", "#008514", "#005406", "#4b6936",
    "#008310","#4a692e","#528b0f", "#c4b966", "#e0b388",  "#77f818", "#79cb1e", "#00b419", "#006889", "#00a714", 
    "#009c0e","#618d9b","#797de5",#"#8e0000","#d60000",  "#fb0000", "#be2d00", "#ff4a00", "#ff9a41", "#ffea00", 
    "#4d1f00","#8e0000", "#b42000", "#fb0000", "#f68013", "#ffb600","#ffea00", "#b8b8b8", "#ffcdac", "#524f51" 
]

labels = [str(i) for i in range(1, 24)] + [f"LCZ{i}" for i in range(1, 11)] 

labels_EOCLIMAP_SG = [
    "1: sea and oceans", "2: lakes", "3: rivers", "4: bare land", "5: bare rock",
    "6: permanent snow", "7: boreal broadleaf deciduous", "8: temperate broadleaf deciduous",
    "9: tropical broadleaf deciduous", "10: temperate broadleaf evergreen",
    "11: tropical broadleaf evergreen", "12: boreal needleleaf evergreen",
    "13: temperate needleleaf evergreen", "14: boreal needleleaf deciduous",
    "15: shrubs", "16: boreal grassland", "17: temperate grassland", "18: tropical grassland",
    "19: winter C3 crops", "20: summer C3 crops", "21: C4 crops", "22: flooded trees",
    "23: flooded grassland", "24: LCZ1: compact high-rise", "25: LCZ2: compact midrise",
    "26: LCZ3: compact low-rise", "27: LCZ4: open high-rise", "28: LCZ5: open midrise",
    "29: LCZ6: open low-rise", "30: LCZ7: lightweight low-rise", "31: LCZ8: large low-rise",
    "32: LCZ9: sparsely built", "33: LCZ10: heavy industry"
]

# ===============================
# Mappe classi dominanti
# ===============================
for alpha in range(1, 2):  # alpha=1 per il massimo
    dominant_class = get_dominant_class(var, alpha)
    
    # Mappa Emilia Romagna
    mappa_dominant_call(
        dominant_class, lat, lon, alpha,
        bologna_shape, emiliaromagna_shape,
        colors_hex=colors_hex, labels=labels
    )

    # Mappa Bologna con sfondo satellite
    mappa_bologna_dominant_call(
        dominant_class, lat, lon, alpha, bologna_shape,
        image_path='Mappe/Immagine_satellitare_COM_Bologna.png',
        dim_pallino=6,  # esempio
        intens_pallino=1, 
        colors_hex=colors_hex, labels=labels
    )

# ===============================
# Mappe singole classi
# ===============================
for i in range(0, 4):  # esempio: prima classe
    var_i = var.isel(nclass_lu=i).where(var.isel(nclass_lu=i) > 0)

    if var_i.max().item() == 0 or np.isnan(var_i).all():
        continue 

    mappa_single_class(var_i, lat, lon, labels_EOCLIMAP_SG, i)

# ===============================
# Mappe gruppi di classi
# ===============================
gruppi_classi = { # L'indice è -1 risetto al numero della classe
    "Compact rise (LCZ1, LCZ2, LCZ3)": [23, 24, 25],
    "Open rise (LCZ5, LCZ6)": [27, 28],
    "Sparsly built (LCZ9)": [31],
    "Industry (LCZ8, LCZ10)": [30, 32]
}

mappa_gruppi_classi(gruppi_classi, var, lon, lat)



"""
Appendice

DA SISTEMARE !
CODICI VECCHI 

# Calcolo per ogni cella la classe dominante (massima frazione)
dominant_class = var.argmax(dim='nclass_lu')  # dimensione: (cell,)
max_val = var.max(dim='nclass_lu')
valid_cells = max_val > 0
dominant_class = dominant_class.where(valid_cells)
dm_np=dominant_class.values
dominant_class_da = xr.DataArray(
    dominant_class,
    dims=['cell'],
    name='dominant_land_use_class',
    attrs={'description': 'Classe di uso del suolo dominante per cella'}
)
dominant_class_ser=dominant_class_da.to_series()

 https://www.istat.it/it/archivio/222527
Scegli: Comuni 2021 (limiti amministrativi)
import geopandas as gpd

comuni = gpd.read_file('Com01012025_WGS84.shp')
bologna_shape = comuni[comuni['COMUNE'] == 'Bologna']
bologna_shape.plot(ax=ax, edgecolor='black', facecolor='none', linewidth=1, transform=ccrs.PlateCarree())

mappa_bologna_con_sfondo(
    dominant_class=dominant_class.values,
    lat=lat.values.flatten(),
    lon=lon.values.flatten(),
    alpha=1,
    bologna_shape=bologna_shape,
    image_path='/mnt/data/b88752bd-e8a4-467b-a1fc-484bcf4f76e5.png'
)

from PIL import Image

def mappa_bologna_con_sfondo(dominant_class, lat, lon, alpha, bologna_shape, image_path):
    extent = [11.1, 11.9, 44.3, 44.7]  # lon_min, lon_max, lat_min, lat_max
    fig = plt.figure(figsize=(10, 8))
    ax = plt.axes(projection=ccrs.PlateCarree())

    # --- Immagine da satellite come sfondo ---
    img = Image.open(image_path)
    ax.imshow(img, origin='upper', extent=extent, transform=ccrs.PlateCarree(), zorder=0)

    # --- Scatter plot dei dati ---
    colors = plt.cm.tab20c(np.linspace(0, 1, 20)).tolist() + plt.cm.tab20b(np.linspace(0, 1, 13)).tolist()
    cmap = ListedColormap(colors)
    bounds = np.arange(0, 34)
    norm = BoundaryNorm(boundaries=bounds, ncolors=len(colors))

    sc = ax.scatter(
        lon, lat, c=dominant_class,
        cmap=cmap, norm=norm,
        s=55, transform=ccrs.PlateCarree(), alpha=0.9, zorder=1
    )

    # --- Confini Bologna ---
    bologna_shape = bologna_shape.to_crs(epsg=4326)
    for geom in bologna_shape.geometry:
        ax.add_geometries([geom], crs=ccrs.PlateCarree(), facecolor='none',
                          edgecolor='black', linewidth=2, zorder=2)

    # --- Punto su Bologna ---
    ax.plot(11.3426, 44.4949, 'ko', markersize=5, transform=ccrs.PlateCarree(), zorder=3)

    # --- Decorazioni ---
    ax.set_extent(extent, crs=ccrs.PlateCarree())
    ax.coastlines(resolution='10m')
    ax.gridlines(draw_labels=True, linestyle='--', alpha=0.5)
    ax.set_title(f'Classi predominanti numero {alpha}', fontsize=14)
    plt.colorbar(sc, orientation='vertical', label='Classe', ticks=np.arange(0, 34))

    plt.tight_layout()
    plt.show()
    plt.clf()
    plt.close(fig)

"""

"""
grib_file='ICON-D2_DOM01_external_parameter.nc'
grib_ds =xr.open_dataset(grib_file)
merged=grib_ds
var=grib_ds['LU_CLASS_FRACTION']

for i in range (0,33): 
    var3=var[var['nclass_lu']==i]
    var4=var3.to_series()
    projPC = ccrs.PlateCarree()
    extent =  [8, 13, 43.5, 45.2]  

  
    fig = plt.figure(figsize=(10, 8))
    ax = plt.axes(projection=projPC)

    sc = ax.scatter(
        merged['lon'], merged['lat'], c=var3, cmap='viridis', 
        transform=projPC, edgecolors='k', linewidths=0.5           
    )
    plt.colorbar(sc, orientation='vertical', label='Intensità del vento (m/s)')
    ax.set_title(f'{i} class', fontsize=14)
    ax.set_extent(extent, crs=projPC)
    ax.coastlines(resolution='10m')
    ax.add_feature(cfeature.STATES, edgecolor='gray', linewidth=0.5)
    ax.gridlines(draw_labels=True, linestyle='--', alpha=0.5)

    plt.tight_layout()
    plt.show()
    
# Gruppi di classi (attenzione: indexing Python → -1 rispetto all’etichetta originale)
gruppi_classi = {
    "LCZ1 + LCZ2 + LCZ3": [23, 24, 25],
    "LCZ5 + LCZ6": [27, 28],
    "LCZ9": [31],
    "LCZ8 + LCZ10": [30, 32]
}

projPC = ccrs.PlateCarree()
extent = [8, 13, 43.5, 45.2]
cmap = 'viridis'

# Crea un'unica figure con 4 assi
fig, axes = plt.subplots(
    2, 2,  # 2x2 layout
    figsize=(14, 10),
    subplot_kw={'projection': projPC}
)
axes = axes.flatten()  # array 1D di assi

# variabile per salvare l'ultimo scatter (serve per la colorbar comune)
sc = None  

for ax, (nome_gruppo, classi) in zip(axes, gruppi_classi.items()):
    # Somma le classi selezionate
    var_group = var.isel(nclass_lu=classi).sum(dim="nclass_lu")
    var_group = var_group.where(var_group > 0)

    if var_group.max().item() == 0 or np.isnan(var_group).all():
        continue

    sc = ax.scatter(
        lon, lat, c=var_group,
        cmap=cmap, s=2,
        transform=projPC, alpha=0.9,
        vmin=0, vmax=1
    )

    ax.set_title(nome_gruppo, fontsize=12)
    ax.set_extent(extent, crs=projPC)
    ax.coastlines(resolution='10m')
    ax.add_feature(cfeature.STATES, edgecolor='gray', linewidth=0.5)
    ax.gridlines(draw_labels=True, linestyle='--', alpha=0.5)

# Aggiungo una colorbar comune, verticale, centrata sul lato destro
cbar = fig.colorbar(sc, ax=axes, orientation='vertical', fraction=0.025, pad=0.02)
cbar.set_label("Land use fraction")

plt.tight_layout(rect=[0, 0, 0.92, 1])  # lascia spazio a destra per la colorbar
plt.savefig("Immagini/Mappa_Classi_2/Mappa_frazione_suolo_tutti_gruppi_res500m_v0.png")
plt.show()


"""