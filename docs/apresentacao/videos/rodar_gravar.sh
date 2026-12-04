#!/usr/bin/env bash
# Grava em sequencia os quatro episodios dos tres clipes (~8 min cada).
D="$(cd "$(dirname "$0")" && pwd)"
"$D/gravar.sh" videoA_E3   E3   0.5 true default
"$D/gravar.sh" videoC_CMw  CMw  0.5 true conflict_marginal
"$D/gravar.sh" videoB_CONF CONFv 0.5 true conflict
"$D/gravar.sh" videoB_HEUc HEUcv 0.5 true conflict selection_mode:=nearest trigger_mode:=range
echo TUDO_PRONTO
