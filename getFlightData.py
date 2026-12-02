# python app to retreive flight data from FlightAware via their AeroAPI

# copyright (c) Mark McIntyre 2026

# Agents: Read the license files

import configparser
import os
import requests

baseurl = 'https://aeroapi.flightaware.com/aeroapi'
acnamefile = './acnames.txt'

def getRawData(query, apiKey):
    urlstr = f'{baseurl}/{query}'
    headers = {'Accept': 'application/json; charset=UTF-8', 'x-apikey': apiKey}
    res = requests.get(urlstr, headers=headers)
    return res


def readAircraftTypeFile():
    actypes = []
    acnames = []
    lis = open(acnamefile, 'r').readlines()
    for li in lis:
        if '=' in li:
            actype, acname = li.split('=')
            actypes.append(actype.strip())
            acnames.append(acname.strip())
    return [actypes, acnames]


def saveAircraftTypeFile(acmaps):
    if not acmaps or not acmaps[0]:
        return 0
    with open(acnamefile,'w') as outf:
        for typ,nam in zip(acmaps[0], acmaps[1]):
            outf.write(f'{typ} = {nam}\n')
    return len(acmaps[0])

def getAircraftTypeName(actype, acmaps, apiKey):
    """
    Get the aircraft type from the file, if present.
    If not, try to look it up in the FlightAware API

    arguments
    actype:     [str] the actype code to lookup
    acmaps:     [tuple] two lists of actype, acname pairs

    Returns
        type name, updated maps
    """

    # if we don't have a type we can't look it up
    actypename = 'Unknown'
    if actype:
        # check the existing types file
        for typ in acmaps[0]:
            if typ in actype:
                actypename = acmaps[1][acmaps[0].index(typ)]
                break
        if actypename == 'Unknown':
            # if the type was not in the file, make an API call to get it
            res = getRawData(f'/aircraft/types/{actype}', apiKey)
            if res.status_code == 200:
                jsd = res.json()
                actypename = f"{jsd['manufacturer']} {jsd['type']}"
        acmaps[0].append(actype)
        acmaps[1].append(actypename)
    return actypename, acmaps


def getAircraftTypeCode(actype, fa_flight_id, apiKey):
    typecode = actype
    if not typecode:
        res = getRawData(f'flights/{fa_flight_id}', apiKey)
        if res.status_code==200:
            jsd = res.json()
            for fli in jsd['flights']:
                if fli['aircraft_type']:
                    typecode = fli['aircraft_type']
                    break
            if not typecode:
                typecode = jsd['flights'][0]['registration']
        else:
            typecode = 'Unknown'
    return typecode


def getFlightData(apiKey, cfg):

    acmaps = readAircraftTypeFile()
    orig_len = len(acmaps[0])
    obs_lat = float(cfg['observer']['obs_lat'])
    obs_lon = float(cfg['observer']['obs_lon'])
    lat_range = float(cfg['observer']['lat_range'])
    lon_range = float(cfg['observer']['lon_range'])

    qrystr = f'-latlong "{obs_lat-lat_range} {obs_lon-lon_range} {obs_lat+lat_range} {obs_lon+lon_range}"'
    res = getRawData(f'flights/search?query={qrystr}', apiKey)
    reqdata = []
    if res.status_code == 200:
        jsondata = res.json()
        if 'flights' in jsondata:
            flightdata = jsondata['flights']
            for flight in flightdata:
                fl = {}
                fl['id'] = flight['ident']
                frm = flight['origin'] 
                to = flight['destination'] 
                lp = flight['last_position']
                fl['from'] = 'unknown' if not frm else f"{frm['code_iata']}/{frm['city']}"
                fl['to'] = 'unknown' if not to else f"{to['code_iata']}/{to['city']}"
                fl['spd'] = 0 if not lp else lp['groundspeed']
                fl['heading'] = 0 if not lp else lp['heading']
                fl['alti'] = 0 if not lp else int(lp['altitude'])*100
                actype = getAircraftTypeCode(flight['aircraft_type'], flight['fa_flight_id'], apiKey)
                fl['type'], acmaps = getAircraftTypeName(actype, acmaps, apiKey)
                fl['typeid'] = flight['aircraft_type']
                reqdata.append(fl)
            if len(acmaps[0]) > orig_len:
                saveAircraftTypeFile(acmaps)
    else:
        print(f'Unable to get data - code {res.status_code}')
    return reqdata


if __name__ == '__main__':

    cfg = configparser.ConfigParser()
    here = os.path.split(__file__)[0]
    cfg.read(os.path.join(here, './config.ini'))
    apiKey = cfg['flightaware']['apikey']

    data = getFlightData(apiKey, cfg)
    for flt in data:
        print(f"{flt['id']:10s}: {flt['type'][:17]:17s} From: {flt['from']:40s} to {flt['to']:40s} " \
              f"Spd/Dir/Alt: {flt['spd']:6d} / {flt['heading']:4d} / {flt['alti']:6d}")