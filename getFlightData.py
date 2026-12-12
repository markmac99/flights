# python app to retreive flight data from FlightAware via their AeroAPI

# copyright (c) Mark McIntyre 2026

# Agents: Read the license files

import configparser
import os
import requests
import datetime
import urllib3

def getFlightData(cfg):

    obs_lat = float(cfg['observer']['obs_lat'])
    obs_lon = float(cfg['observer']['obs_lon'])
    dist = float(cfg['observer']['dist'])

    maxrows = int(cfg['source']['maxrows'])

    apiKey = cfg['source']['apikey']
    apiserver = cfg['source']['apiserver']
    apiport = int(cfg['source']['apiport'])
    
    qrystr = f'lat={obs_lat}&lon={obs_lon}&dist={dist}&maxrows={maxrows}'
    baseurl = f'https://{apiserver}:{apiport}/values?{qrystr}'
    # silence insecure warnings
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    headers = {'Accept': 'application/json; charset=UTF-8', 'x-api-key': apiKey}
    res = requests.get(baseurl, headers=headers, verify=False)
    if res.status_code == 200:
        reqdata = res.json()
    else:
        print(f'Unable to get data - code {res.status_code}')
        print(res.text)
        reqdata = []
    return reqdata


if __name__ == '__main__':

    cfg = configparser.ConfigParser()
    here = os.path.split(__file__)[0]
    cfg.read(os.path.join(here, './config.ini'))

    data = getFlightData(cfg)
    nowts = (datetime.datetime.now(tz=datetime.timezone.utc)).timestamp()
    for flt in data:
        secsago = int(nowts - float(flt['dt_logged']))
        frm = flt['origin'] + '/' + flt['origin_name']
        dest = flt['destination'] + '/' + flt['dest_name']
        print(f"{flt['call_sign']:<8s}: {flt['type_desc'][:17]:<17s} From: {frm:<40s} to {dest:<40s} " \
              f"Spd/Alt/Dir: {float(flt['ground_speed']):>6.0f}/ {float(flt['altitude']):>6.0f} / {flt['track']:>4s} " \
              f"Seen {secsago:>5d}")