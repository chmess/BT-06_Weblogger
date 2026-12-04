#!/usr/bin/env python3
"""Explicit private installation of a registered manual; no daemon changes."""
import argparse
from pathlib import Path
import sys
import urllib.request
from urllib.parse import urlsplit

ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from backend.common.manuals import CATALOG,MAX_BYTES,Manuals


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('manual',choices=CATALOG)
    parser.add_argument('--root',type=Path,default=ROOT,help='Datenwurzel wie beim Weblogger; relative Pfade gelten ab aktuellem Arbeitsverzeichnis')
    source=parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--download',action='store_true');source.add_argument('--file',type=Path)
    args=parser.parse_args()
    if args.download:
        with urllib.request.urlopen(CATALOG[args.manual]['source'],timeout=30) as response:
            final=urlsplit(response.url)
            if final.scheme!='https' or final.hostname!='d.tzonedigital.com':raise ValueError('Unerwartete Herstellerweiterleitung.')
            data=response.read(MAX_BYTES+1)
    else:
        with args.file.open('rb') as stream:data=stream.read(MAX_BYTES+1)
    path=Manuals(args.root.resolve()/'private/manuals').install(args.manual,data)
    print('Anleitung privat lokal installiert: '+str(path))


if __name__=='__main__':main()
