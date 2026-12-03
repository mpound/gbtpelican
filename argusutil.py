import numpy as np
from dysh.util import uniq
from gbtpipe import Weather,PipeLogging
from astropy.time import Time
import astropy.units as u
import argparse
import os
import sys
def calc_weather(sdf,scan,verbose=False,pl=None):
    """Calculate weather parameters from local copy of GBO weather data in $GBTWEATHER.

    Parameters
    ----------
    sdf : GBTFITSLoad
        The SDFITS data
    scan : int
        Scan number of a VANE scan in the data
    verbose: bool
        verbose or not
    pl: PipeLogging.Logging
        logger instance. Default None is no logging
    """
    #pl = PipeLogging.Logging()  #None currently fails in gbtpipe master branch
    w = Weather()  # will use $GBTWEATHER location for weather data
    tsys = np.zeros(16)
    sdf.select(scan=scan,ifnum=0,plnum=0)
    restfreq=uniq(sdf.selection.final['RESTFREQ'])[0]
    tmjd = Time(sdf.selection.final['UTC']).mjd
    sdf.clear_selection()
    tau = []
    tatm = []
    tcold = (54 - 0.6 * u.GHz**-1 * (restfreq*u.Hz - 77 * u.GHz)).value
    for mjd in tmjd:
         tatm.append(w.retrieve_zenith_opacity(integration_mjd_timestamp=mjd,freq_hz=restfreq,log=pl,request='Tatm'))
         tau.append(w.retrieve_zenith_opacity(integration_mjd_timestamp=mjd,log=pl,request='Opacity',freq_hz=restfreq))
    meantau = np.mean(tau)
    meantatm = np.mean(tatm)
    for b in range(16):
        if verbose:
            print(f"doing scan={s} beam={b} {meantau=} {meantatm=}")
        tsys[b] = sdf.vanecal(scan=scan, fdnum=b, zenith_opacity=meantau, tatm=meantatm,flag_vegas=True,apply_flags=True)
    tsys = np.squeeze(tsys)
    if verbose:
        print(f"scan {s} {tsys=}")
    return {"meantau":meantau,"meantatm":meantatm,"tcold":tcold,"tsys":tsys}

def xyplot(xdeg:np.ndarray,ydeg:np.ndarray,title:str,unit:str|u.Unit):
    x=(xdeg*u.degree).to(unit)
    y=(ydeg*u.degree).to(unit)
    plt.title(title)
    plt.xlabel(fr'$\Delta\alpha$ ({unit})')
    plt.ylabel(fr'$\Delta\delta$ ({unit})')
    plt.gca().invert_xaxis()
    plt.plot(x,y)
    plt.show()
