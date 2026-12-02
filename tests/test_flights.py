# copyright Mark McIntyre, 2026

# test_flights.py

import os
import configparser

from getFlightData import readAircraftTypeFile, saveAircraftTypeFile
from getFlightData import getAircraftTypeCode, getAircraftTypeName, getFlightData


cfg = configparser.ConfigParser()
cfg.read(os.path.join('.', 'config.ini'))
apiKey = cfg['flightaware']['apikey']


def test_loadAcFile():
    acmaps = readAircraftTypeFile()
    assert 'mappings' in acmaps

def test_saveEmptyAcFile():
    assert saveAircraftTypeFile(None) == 0

def test_saveEmptyAclist():
    acnames = configparser.ConfigParser()
    assert saveAircraftTypeFile(acnames) == 0

def test_saveGoodAcFile():
    acmaps = readAircraftTypeFile()
    lenmaps = len(acmaps['mappings'].keys())
    assert saveAircraftTypeFile(acmaps) == lenmaps

def test_getGoodTypeCode():
    actype = 'b772'
    ident = 'GMILS'
    fa_flight_id = "GMILS-1796200734-adhoc-790p"
    assert getAircraftTypeCode(actype, ident, fa_flight_id, apiKey) == 'b772'

def test_getMissingFlightInfo():
    actype = None
    ident = 'GMILS'
    fa_flight_id = "GMILS-1796200734-adhoc-790p"
    assert getAircraftTypeCode(actype, ident, fa_flight_id, apiKey) == 'G-MILS'

def test_getMissingTypeCode():
    actype = None
    ident = 'RRR2227'
    fa_flight_id = "RRR2227-1796071710-eb-280p"
    res = getAircraftTypeCode(actype, ident, fa_flight_id, apiKey) 
    assert (res == 'ZZ-336' or res == 'RRR2227')

def test_getGoodAircraftTypeName():
    actype = 'b772'
    ident = 'BA345'
    acmaps = readAircraftTypeFile()
    typename, acmaps = getAircraftTypeName(actype, ident, acmaps, apiKey)
    assert typename == 'Boeing 777-200'

def test_getMissingAircraftTypeName():
    actype = 'XXX'
    ident = 'YYY'
    acmaps = readAircraftTypeFile()
    orig_len = len(acmaps['mappings'].keys())
    typename, acmaps = getAircraftTypeName(actype, ident, acmaps, apiKey)
    assert typename == 'YYY'
    assert len(acmaps['mappings'].keys()) > orig_len
    assert acmaps['mappings'][actype] == 'YYY'

def test_getFlightData():
    res = getFlightData(apiKey, cfg)
    if '429' in res:
        assert True
    else:
        assert res
