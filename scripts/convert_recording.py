"""NFR-01: convert an actual browser recording to a submission-ready H.264/AAC MP4 locally."""
import argparse
import shutil
import subprocess
from pathlib import Path


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',type=Path,required=True)
    ap.add_argument('--output',type=Path,required=True)
    args=ap.parse_args()
    if not args.input.is_file():raise SystemExit('Input recording does not exist')
    if args.output.exists():raise SystemExit('Output exists; refusing to overwrite a recording')
    if args.output.suffix.lower()!='.mp4':raise SystemExit('Output must use the .mp4 extension')
    ffmpeg=shutil.which('ffmpeg')
    if not ffmpeg:raise SystemExit('Install ffmpeg or use a browser with native MP4 recording support')
    args.output.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run([ffmpeg,'-nostdin','-n','-i',str(args.input),'-c:v','libx264','-crf','20',
                    '-pix_fmt','yuv420p','-c:a','aac','-movflags','+faststart',str(args.output)],check=True)
    print('Converted recording:',args.output)


if __name__=='__main__':main()
