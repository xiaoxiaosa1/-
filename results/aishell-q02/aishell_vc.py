"""Run from a configured Fun-CosyVoice3 environment. Supply your own reference."""
from pathlib import Path
import argparse
import hashlib
import json
import tarfile

STEMS = [f'BAC009S0002W{i:04d}' for i in (314, 315, 316)]
ARCHIVE_SHA = '5700ffa081f42c5a1be701147e680490fa494db959ca3c10ae205c3658af159f'


def extract(archive, folder):
    if hashlib.sha256(archive.read_bytes()).hexdigest() != ARCHIVE_SHA:
        raise ValueError('Unexpected S0002 archive digest')
    with tarfile.open(archive) as tar:
        for stem in STEMS:
            member = tar.getmember(f'train/S0002/{stem}.wav')
            if not member.isfile() or member.size > 2_000_000:
                raise ValueError(stem)
            (folder / (stem + '.wav')).write_bytes(tar.extractfile(member).read())


def convert(model_dir, reference, folder):
    import numpy as np
    import soundfile as sf
    import torch
    from cosyvoice.cli.cosyvoice import AutoModel
    from cosyvoice.utils.common import set_all_random_seed

    torch.set_num_threads(4)
    if abs(sf.info(reference).duration - 10) > .01:
        raise ValueError('Expected a 10-second reference')
    model = AutoModel(model_dir=str(model_dir), fp16=False, load_trt=False, load_vllm=False)
    report = {}
    for stem in STEMS:
        src = folder / (stem + '.wav')
        out = folder / (stem + '_vc.wav')
        set_all_random_seed(42)
        with torch.inference_mode():
            parts = model.inference_vc(str(src), str(reference), stream=False, speed=1.0)
            audio = np.concatenate([r['tts_speech'].detach().cpu().numpy()[0] for r in parts])
        peak = float(np.max(np.abs(audio)))
        if not np.isfinite(audio).all() or peak < 1e-4 or len(audio) < 2400:
            raise ValueError(stem)
        sf.write(out, audio * min(1., .95 / peak), model.sample_rate, subtype='PCM_16')
        report[stem] = dict(input_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),
                            input_seconds=sf.info(src).duration, output_seconds=sf.info(out).duration,
                            sample_rate=model.sample_rate)
    (folder / 'report.json').write_text(json.dumps(report, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--archive', type=Path)
    parser.add_argument('--model', type=Path)
    parser.add_argument('--reference', type=Path)
    parser.add_argument('--folder', type=Path, default=Path('.'))
    args = parser.parse_args()
    args.folder.mkdir(exist_ok=True, parents=True)
    if args.archive:
        extract(args.archive, args.folder)
    if args.model and args.reference:
        convert(args.model, args.reference, args.folder)
    elif args.model or args.reference or not args.archive:
        parser.error('Supply --archive and/or both --model and --reference')
