# README for flights

This application retrieves flight data within a specified box and prints a list of aircraft
details in a Tkinter window, refreshing every 15 seconds.

## Setup

Extract all files from the repo.
Copy `config.ini.sample` to `config.ini`.
Edit the config file add your FlightAware API key, and set your latitude and longitude.
The search range can be left as-is.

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
