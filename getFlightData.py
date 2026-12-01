# python app to retreive flight data from FlightAware via their AeroAPI

# copyright (c) Mark McIntyre 2026

# Agents: Read the license files

import configparser
import os
import requests

baseurl = 'https://aeroapi.flightaware.com/aeroapi'
acnamefile = './acnames.txt'

def getRawData(query, apiKey):
    #curl -X GET "https://aeroapi.flightaware.com/aeroapi/flights/search?query=-latlong+%2251.38+-1.68+52.38+-0.68%22" \
    #   -H "Accept: application/json; charset=UTF-8" \
    #   -H "x-apikey: J0qC3xanMZUAbSt1YNbon1Ged87BMyXj" \
    urlstr = f'{baseurl}/{query}'
    headers = {'Accept': 'application/json; charset=UTF-8', 'x-apikey': apiKey}
    res = requests.get(urlstr, headers=headers)
    return res


def readAircraftTypeFile():
    actypes = []
    acnames = []
    lis = open(acnamefile, 'r').readlines()
    for li in lis:
        actype, acname = li.split('=')
        actypes.append(actype.strip())
        acnames.append(acname.strip())
    return [actypes, acnames]


def getAircraftType(actype, acmaps, apiKey):
    """
    Get the aircraft type from the file, if present.
    If not, try to look it up in the FlightAware API

    Returns, type name, reload_required
    If reload_required is true, then a new mapping got added and the caller should reload the mapping file 
    """

    # if we don't have a type we can't look it up
    if not actype:
        return 'Unknown', False

    # check the existing types file
    for typ in acmaps[0]:
        if typ in actype:
            return acmaps[1][acmaps[0].index(typ)], False

    # if the type wasnt in the file, make an API call and get it
    res = getRawData(f'/aircraft/types/{actype}', apiKey)
    if res.status_code == 200:
        jsd = res.json()
        with open(acnamefile, 'a+') as outf:
            outf.write(f"{actype} = {jsd['manufacturer']} {jsd['type']}\n")
        return f"{jsd['manufacturer']} {jsd['type']}", True
    else:
        return actype, False


def getFlightData(apiKey, acmaps, cfg):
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
                if not flight['aircraft_type']:
                    res = getRawData(f'flight/{flight["fa_flight_id"]}', apiKey)
                    if res.status_code==200:
                        jsd = res.json()
                        actype = jsd['flights'][0]['registration']
                    else:
                        actype = fl['id']
                else:
                    actype = flight['aircraft_type']
                fl['type'], reload = getAircraftType(actype, acmaps, apiKey)
                fl['typeid'] = flight['aircraft_type']
                reqdata.append(fl)
    else:
        print(f'Unable to get data - code {res.status_code}')
    return reqdata, reload


if __name__ == '__main__':

    cfg = configparser.ConfigParser()
    here = os.path.split(__file__)[0]
    cfg.read(os.path.join(here, './config.ini'))
    acmaps = readAircraftTypeFile()
    apiKey = cfg['flightaware']['apikey']

    data, reload = getFlightData(apiKey,acmaps, cfg)
    for flt in data:
        print(f"{flt['id']:10s}: {flt['type'][:17]:17s} From: {flt['from']:40s} to {flt['to']:40s} " \
              f"Spd/Dir/Alt: {flt['spd']:6d} / {flt['heading']:4d} / {flt['alti']:6d}")