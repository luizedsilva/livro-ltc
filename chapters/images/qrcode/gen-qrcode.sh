#!/bin/bash

SIMTLC_URL="${SIMTLC_URL:-https://luizedsilva.github.io/simtlc}"

qrencode -o syntaxTree.png "${SIMTLC_URL}/arvore/"
qrencode -o er-af.png "${SIMTLC_URL}/er-af/"
qrencode -o lr.png "${SIMTLC_URL}/lr/"
qrencode -o cyk.png "${SIMTLC_URL}/cyk/"
qrencode -o mt.png "${SIMTLC_URL}/mt/"
qrencode -o mvs.png "${SIMTLC_URL}/mvs/"
qrencode -o ativTree.png "${SIMTLC_URL}/ativacao/"

qrencode -o bombeamento.png "${SIMTLC_URL}/bombeamento/"
qrencode -o jsimples.png "https://luizedsilva.github.io/jsimples/"
qrencode -o jsimples-v2.png "https://jsimples.joaoragazzo.dev/v2/"
qrencode -o conversor-mips.png "https://conversor-codigo-para-maquina-real.vercel.app/"
