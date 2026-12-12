$ErrorActionPreference='Continue'
$root='C:\Users\Radhika\Mana_Vizhippunarvu'
& 'C:\Users\Radhika\AppData\Local\Programs\Python\Python312\python.exe' -m venv "$root\.venv3d"
$p="$root\.venv3d\Scripts\python.exe"
& $p -m pip install -q torch torchvision --index-url https://download.pytorch.org/whl/cpu
& $p -m pip install -q "git+https://github.com/microsoft/MoGe.git" opencv-python-headless pillow numpy huggingface_hub
& $p -c "
from huggingface_hub import snapshot_download
print(snapshot_download('Ruicheng/moge-2-vitl-normal', local_dir=r'$root\models\moge2_vitl_normal'))
"
"DONE"
