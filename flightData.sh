#!/bin/bash

here="$( cd "$(dirname "$0")" >/dev/null 2>&1 ; pwd -P )"
cd $here
if [ ! -f ~/vFlight/bin/activate ] ; then
    echo Creating python virtualenv....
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
echo "starting app..."
python $here/gui.py