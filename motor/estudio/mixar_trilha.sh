#!/bin/bash
# uso: ./mixar_trilha.sh trilha.mp3
set -e; D=52.8; cd /home/claude/motion
ffmpeg -v error -y -i "$1" -af "aresample=48000,afade=t=out:st=$(echo "$D-2.5"|bc):d=2.5,apad=whole_dur=$D,atrim=0:$D" -ac 2 trilha_el.wav
ffmpeg -v error -y -i trilha_el.wav -i voz.wav -i sfx.wav -filter_complex "[0]loudnorm=I=-16[m0];[m0]volume=0.9[m];[1]asplit[v1][v2];[m][v1]sidechaincompress=threshold=0.05:ratio=3:attack=20:release=300[md];[md][v2][2]amix=inputs=3:normalize=0:weights=0.5 1 0.3,atrim=0:$D" pre.wav
ffmpeg -v error -y -i pre.wav -af "alimiter=limit=0.8:level=false,loudnorm=I=-16:TP=-2:LRA=20,apad=whole_dur=$D,atrim=0:$D" -ar 48000 mix.wav
ffmpeg -v error -y -i visual.mp4 -i mix.wav -c:v copy -c:a aac -b:a 192k -movflags +faststart 2026-12-18-curioso-ou-pronto.mp4
ffmpeg -hide_banner -nostats -i 2026-12-18-curioso-ou-pronto.mp4 -af ebur128=peak=true -f null - 2>&1 | grep -E "I:|Peak:" | tail -2
