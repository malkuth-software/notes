#!/bin/bash
# cc.sh ARGS... : the private clang with the stock resources and the SDK.
. /Volumes/Storage/priroda/requests/env.sh >/dev/null
cd "$OLDPWD"
exec ${SHAPER:-/Volumes/Storage/priroda/requests/shaper/clang-23} -resource-dir $STOCK/lib/clang/23 -isysroot "$(xcrun --show-sdk-path)" "$@"
