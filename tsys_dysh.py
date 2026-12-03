#!/usr/bin/env python
import numpy as np
from dysh.fits.gbtfitsload import GBTOffline
from argusutil import calc_weather
from pprint import pprint
import argparse
import os
import sys


if __name__ == "__main__":
    parser = argparse.ArgumentParser(prog=sys.argv[0],description="Calculate system temperatures per beam and scan in a given GBT Argus session. SDFITS_DATA and GBTWEATHER environment variables must be set.")
    parser.add_argument("--session","-s",type=str, help="Session to reduce, e.g. AGBT25B_386_01", default=None, required=True)
    parser.add_argument("--scan","-n",type=int, help="scan to reduce. default is all scans",default=None)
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
    if args.scan:
        scans = [args.scan]
    else:
        scans=a[a['OBJECT']=='VANE']['SCAN'].tolist()
    if args.verbose:
        print('VANE scans:',scans)
    out_weather={}
    for s in scans:
        out_weather[s] = calc_weather(sdf,s,args.verbose)
    if args.verbose:
        print(out_weather)
    else:
        for k,v in out_weather.items():
            print(f"Scan {k} Tsys={v['tsys']}")
            #pprint(v['tsys'])
