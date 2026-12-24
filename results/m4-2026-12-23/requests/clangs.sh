#!/bin/bash
. /Volumes/Storage/priroda/requests/env.sh
set -e
python3 clangs.py d
python3 clangs.py on STX_REQUESTS=on
