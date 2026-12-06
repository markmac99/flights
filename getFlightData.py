# python app to retreive flight data from FlightAware via their AeroAPI

# copyright (c) Mark McIntyre 2026

# Agents: Read the license files

import configparser
import os
import requests
import datetime
import urllib3

def getRawData(query, apiKey):
    baseurl = 'https://metsatpi:8081/values'
    # silence insecure warnings
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    headers = {'Accept': 'application/json; charset=UTF-8', 'x-api-key': apiKey}
    res = requests.get(baseurl, headers=headers, verify=False)
    return res


def getFlightData(apiKey, cfg):

    obs_lat = float(cfg['observer']['obs_lat'])
    obs_lon = float(cfg['observer']['obs_lon'])
    dist = float(cfg['observer']['dist'])

    maxrows = int(cfg['source']['maxrows'])
    
    qrystr = f'?lq6={obs_lat}&lon={obs_lon}&dist={dist}&maxrows={maxrows}'
    res = getRawData(qrystr, apiKey=apiKey)
    if res.status_code == 200:
        reqdata = res.json()
    else:
        print(f'Unable to get data - code {res.status_code}')
    return reqdata


if __name__ == '__main__':

    cfg = configparser.ConfigParser()
    here = os.path.split(__file__)[0]
    cfg.read(os.path.join(here, './config.ini'))
    apiKey = cfg['flightaware']['apikey']

    data = getFlightData(apiKey, cfg)
    nowts = (datetime.datetime.now(tz=datetime.timezone.utc)).timestamp()
    for flt in data:
        secsago = int(nowts - float(flt['dt_logged']))
        print(f"{flt['call_sign']:<8s}: {flt['aircraft_id'][:17]:<17s} From: {flt['from']:<40s} to {flt['to']:<40s} " \
              f"Spd/Alt/Dir: {float(flt['ground_speed']):>6.0f}/ {float(flt['altitude']):>6.0f} / {flt['track']:>4s} " \
              f"Seen {secsago:>5d}")