#!/bin/bash

here="$( cd "$(dirname "$0")" >/dev/null 2>&1 ; pwd -P )"
cd $here
if [ ! -f ~/vFlight/bin/activate ] ; then
    python -m venv ~/vFlight
    source ~/vFlight/bin/activate
    pip install -r $here/requirements.txt
else
    source ~/vFlight/bin/activate
fi
mkdir -p ~/.fonts
if [ ! -f ~/.fonts/Doto-VariableFont_ROND,wght.ttf ] ; then 
    cp $here/fonts/Doto* ~/.fonts
fi
python $here/gui.py