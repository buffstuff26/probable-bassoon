one(){ node shots.js r $1 $2 && python3 comp.py run $1 $2; }
one 0 612 & one 612 1224 & one 1224 1836 & one 1836 2448 & wait
printf "file '%s'\n" c_00000.mkv c_00612.mkv c_01224.mkv c_01836.mkv > c.txt
ffmpeg -v error -y -f concat -safe 0 -i c.txt -i audio.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -movflags +faststart gym_mistakes_v3.mp4 && echo DONE
