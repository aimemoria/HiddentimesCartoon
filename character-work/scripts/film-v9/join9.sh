cd /root/d7; rm -rf /tmp/cl; mkdir /tmp/cl; python3 - <<'P'
import os
from PIL import Image
for i in range(10):Image.new('RGB',(512,288)).save(f'/tmp/cl/{i:04d}.png')
bad=[f for f in range(708) if not os.path.exists(f'rough9/{f:04d}.png')]
for f in range(708):
    if f not in bad:os.symlink(f'/root/d7/rough9/{f:04d}.png',f'/tmp/cl/{f+10:04d}.png')
print('missing',bad)
P
O=/mnt/project-files/blender-film/asset-first/tests/tea-scene-rough-v2.mp4
ffmpeg -v error -y -framerate 24 -i /tmp/cl/%04d.png -i scene9.wav -vf "scale=1280:720:flags=lanczos,format=yuv420p" -c:v libx264 -crf 18 -preset medium -c:a aac -b:a 192k -shortest -movflags +faststart $O
ffprobe -v error -show_entries stream=codec_name,width,height,duration -of csv=p=0 $O; ls -la $O
