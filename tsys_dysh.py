#!/usr/bin/env python
import numpy as np
from dysh.fits.gbtfitsload import GBTFITSLoad, GBTOffline
from dysh.util import uniq
from gbtpipe import Weather,PipeLogging
from astropy.time import Time
import astropy.units as u
import argparse
import os
import sys

def calc_tsys(sdf,s,w,pl,verbose=False):
    tsys = np.zeros(16)
    sdf.select(scan=s,ifnum=0,plnum=0)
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
        tsys[b] = sdf.vanecal(scan=s, fdnum=b, zenith_opacity=meantau, tatm=meantatm,flag_vegas=True,apply_flags=True)
    if verbose:
        print(f"scan {s} {tsys=}")
    return tsys

if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog=sys.argv[0],description="Calculate system temperatures per beam and scan in a given GBT Argus session. SDFITS_DATA and GBTWEATHER environment variables must be set.")
    parser.add_argument("--session","-s",type=str, help="Session to reduce, e.g. AGBT25B_386_01", default=None, required=True)
    parser.add_argument('--verbose', '-v', default=False, action='store_true', help='verbose mode')
    args = parser.parse_args()
    if os.getenv("GBTWEATHER",None) is None:
        print("$GBTWEATHER must be set to point to directory containing weather coefficient files")
        sys.exit(255)
    if os.getenv("SDFITS_DATA",None) is None:
        print("$SDFITS_DATA must be set to point to directory containing session data.")
        sys.exit(255)

    sdf=GBTOffline(args.session)
    a=sdf.get_summary()
    scans=a[a['OBJECT']=='VANE']['SCAN'].tolist()
    if args.verbose:
        print('VANE scans:',scans)
    pl=PipeLogging.Logging()
    w = Weather()  # will use $GBTWEATHER location for weather data
    tsys={}
    for s in scans:
        tsys[s] = calc_tsys(sdf,s,w,pl,args.verbose)
    print(tsys)        
