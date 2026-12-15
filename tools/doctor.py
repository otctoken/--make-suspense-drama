"""Offline check. Temporary frames and audio are discarded."""
import json, subprocess as sp, sys, tempfile, wave
from pathlib import Path
root = Path(__file__).resolve().parents[1]
skill = root / '.agents/skills/make-suspense-drama'
scripts = skill / 'scripts'
def run(*args, cwd=root):
    return sp.check_output(args, cwd=cwd, text=True).strip()
def require(ok, message):
    if not ok:
        raise RuntimeError(message)
def test():
    require(sys.version_info >= (3,10),'Python 3.10+ required')
    require((skill/'SKILL.md').is_file(),'Missing repository skill')
    expected = json.loads((root/'package.json').read_text())['dependencies']['@napi-rs/canvas']
    actual = json.loads((root/'node_modules/@napi-rs/canvas/package.json').read_text())['version']
    require(actual == expected,'Run npm ci for the specified Canvas version')
    require(int(run('node','-p','process.versions.node.split(".")[0]')) >= 20,'Node 20+ required')
    print('Node',run('node','-v'),'Canvas',actual,'Python',sys.version.split()[0])
    require('Noto Sans CJK SC' in run('fc-list',':lang=zh','family'),'Missing Noto Sans CJK SC')
    py=root/'.venv/bin/python'
    run(py,'-m','pip','check')
    found={x.lower().replace('_','-') for x in run(py,'-m','pip','freeze').splitlines()}
    require(all(x.lower() in found for x in (root/'requirements.txt').read_text().splitlines() if x.strip()),'ZipVoice dependencies changed')
    run('bash',scripts/'zipvoice_models.sh','--check')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp)
        # Model-bundled fixture for the offline smoke test only, never a cast voice.
        prompt=root/'.cache/zipvoice/sherpa-onnx-zipvoice-zh-en-emilia/prompt.wav'
        print('Testing ZipVoice Chinese inference on CPU...',flush=True)
        run(py,scripts/'zipvoice_tts.py','--prompt-wav',prompt,
            '--prompt-text','周日被我射熄火了，所以今天是周一。',
            '--text','雨停了。','--steps','4','--output',d/'voice.wav')
        with wave.open(str(d/'voice.wav'),'rb') as wav:
            require((wav.getframerate(),wav.getsampwidth(),wav.getnchannels())==(48000,2,1)
                    and wav.getnframes()>4800,'Unexpected ZipVoice WAV')
        print('PASS: ZipVoice offline Chinese synthesis, 48 kHz mono PCM')

        run(sys.executable,scripts/'continuity.py','init',cwd=d)
        cfg=json.loads((d/'image-policy.json').read_text())
        require(cfg==dict(first=None,later=None,series=100,overrides={}),'Unexpected default budget')
        run('ffmpeg','-v','error','-f','lavfi','-i','sine=frequency=440:duration=1','-ar','48000',d/'tone.wav')
        (d/'shot.mjs').write_text("""
import {ease,reach} from %s;
export const width=320,height=180,fps=30,frames=30,audio=%s;
export function draw(ctx,{f}){
  const a=reach([20,32],[60+ease(f,0,29)*60,55],60,55);
  if(a.error>0.01) throw Error('IK');
  ctx.fillStyle='white';ctx.font='26px "Noto Sans CJK SC"';
  ctx.fillText('悬疑 · 灯塔',25,134);
  ctx.fillRect(...a.hand,10,10);
}
"""%(json.dumps((scripts/'motion.mjs').as_uri()),json.dumps(str(d/'tone.wav'))),encoding='utf-8')
        out=d/'check.mp4'
        run('node',scripts/'render.mjs',d/'shot.mjs',out)
        streams=json.loads(run('ffprobe','-v','error','-show_streams','-of','json',out))['streams']
        v,a=streams
        require((v['codec_name'],int(v['nb_frames']),a['codec_name'],a['sample_rate'])==('h264',30,'aac','48000'),'Unexpected video or audio')
        require(all(abs(float(x['duration'])-1)<.05 for x in streams),'A/V duration mismatch')
        print('PASS: budget, IK, fonts, 30 frames, H.264 + AAC 48 kHz, 1 second')
if __name__=='__main__':
    try: test()
    except (OSError,ValueError,RuntimeError,sp.CalledProcessError) as e:
        sys.exit(f'Environment check failed: {e}. Run bash tools/setup.sh')
