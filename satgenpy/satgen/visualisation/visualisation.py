import math
import ephem
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature


def plot_constellation(satellites, ground_stations, epoch_str, 
                       date_str, num_sats_per_orb=None, isls=None,
                       gsls=None, out_path="constellation.png"):
    observer = ephem.Observer()
    observer.epoch = epoch_str
    observer.date = date_str
    observer.lat = 0
    observer.lon = 0
    observer.elevation = 0

    s_lats, s_lons, s_alts = [], [], []
    for sat in satellites:
        sat.compute(observer)
        s_lats.append(math.degrees(sat.sublat))
        s_lons.append(math.degrees(sat.sublong))
        s_alts.append(sat.elevation)

    g_lats = [float(g['latitude_degrees_str']) for g in ground_stations]
    g_lons = [float(g['longitude_degrees_str']) for g in ground_stations]

    fig = plt.figure(figsize=(16, 8))
    ax = plt.axes(projection=ccrs.PlateCarree())
    ax.set_global()

    ax.add_feature(cfeature.LAND, facecolor="#e8e4dc", zorder=0)
    ax.add_feature(cfeature.OCEAN, facecolor="#d6e6f0", zorder=0)
    ax.coastlines(linewidth=0.4, color="#666666", zorder=1)
    ax.gridlines(draw_labels=True, linewidth=0.3,
                 color="gray", alpha=0.4, linestyle="--")

    if isls:
        for a, b in isls:
            ax.plot([s_lons[a], s_lons[b]], [s_lats[a], s_lats[b]],
                    color="steelblue", linewidth=0.5, alpha=0.7,
                    transform=ccrs.Geodetic(), zorder=2)

    if gsls:
        for g in range(len(gsls)):
            for conn in range(len(gsls[g])):
                ax.plot([g_lons[g], s_lons[gsls[g][conn][1]]], [g_lats[g], s_lats[gsls[g][conn][1]]],
                        color="green", linewidth=1.0, alpha=0.7,
                        transform=ccrs.Geodetic(), zorder=2)


    if num_sats_per_orb:
        planes = [i // num_sats_per_orb for i in range(len(satellites))]
        sc = ax.scatter(s_lons, s_lats, c=planes, cmap="hsv", s=14,
                        transform=ccrs.PlateCarree(), zorder=3,
                        edgecolors="black", linewidths=0.2)
        fig.colorbar(sc, ax=ax, label="orbital plane",
                     orientation="vertical", shrink=0.7, pad=0.02)
    else:
        ax.scatter(s_lons, s_lats, s=14, color="crimson",
                   transform=ccrs.PlateCarree(), zorder=3)
        ax.scatter(g_lons, g_lats, s=20, color="black",
                   transform=ccrs.PlateCarree(), zorder=3)

    ax.set_title(f"Constellation at {date_str}")
    fig.savefig(out_path, dpi=150, bbox_inches="tight")
    plt.close(fig)

    print(f"saved {out_path} | altitude {min(s_alts)/1000:.1f} -- {max(s_alts)/1000:.1f} km")