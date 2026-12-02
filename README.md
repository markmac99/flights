# README for flights

This application retrieves flight data from FlightAware, within a specified box and prints a list of aircraft
details onscreen refreshing every 15 seconds.

## Installation

Firstly, you will need AeroAPI key from FlightAware. You can get this from [their website](https://www.flightaware.com/commercial/aeroapi/#pricing-cards). The personal tier is free.

Next extract all files from the repo.
Copy `config.ini.sample` to `config.ini`.
Edit the config file, add your FlightAware API key, and set your latitude and longitude.
The search range and refresh period can be left as-is.

If you refresh more often than every thirty seconds, its likely you'll exceed the API quota for a free account.

## Font Installation

If you're installing on Linux or Raspberry Pi a Courier font will be used.

For other OSes follow the standard instructions for that OS to install the Doto font.

* [MacOS](https://support.apple.com/en-us/HT201749)
* [Windows](https://support.microsoft.com/en-us/help/314960/how-to-install-or-remove-a-font-in-windows)

## Run the application

Open a Terminal window, navigate to ~/source/flights, and type

``` bash
./flightData.sh
```

## Missing Aircraft Type

Sometimes, a flight will come up with the callsign or ident instead of the aircraft type. This happens because  information is missing in the feed from FlightAware.

Sometimes this will resolve itself automatically, but if all else fails, you can look up the callsign
on FlightRadar24, then edit the `acnames.ini` and update the mapping file to replace the callsign with the correct name.

``` bash
RRR2227 = RRR2227
```

change to

``` bash
RRR2227 = KC2 Voyager
```
