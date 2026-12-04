"""Generate original sample footage and process it through the pipeline."""
import argparse
import json
from pathlib import Path
import numpy as np
from video import WIDTH, HEIGHT, FPS, decode, encode, analyze, rank_windows, render, verify

def fixture(path):
    frames=[]
    for i in range(FPS*8):
        frame=np.zeros((HEIGHT,WIDTH,3),dtype=np.uint8)
        frame[:]=[18,33,49]
        frame[::36,:,:]=[35,55,73]
        frame[:,::64,:]=[35,55,73]
        # Slow motion, then a faster sweep, then a slow return.
        if i<24:x=70+i*2
        elif i<60:x=118+(i-24)*11
        else:x=514-(i-60)*6
        x=min(WIDTH-52,x)
        frame[145:213,x:x+52,:]=[60,220,175]
        frame[156:202,x+12:x+40,:]=[235,245,252]
        frames.append(frame)
    encode(frames,path,WIDTH,HEIGHT)

def run(output, source=None):
    output.mkdir(parents=True,exist_ok=True)
    if source is None:
        source=output/"source.mp4"
        fixture(source)
    frames=decode(source)
    scores,centers=analyze(frames)
    candidates=rank_windows(scores)
    path=output/"vertical.mp4"
    render(frames,centers,candidates[0],path)
    report={"method":"CPU motion baseline; no semantic model",
            "sampled_frames":len(frames),"sample_fps":FPS,
            "candidates":candidates,"selected":candidates[0],
            "tracking_centers":[round(x,2) for x in centers],
            "output":verify(path)}
    (output/"report.json").write_text(json.dumps(report,indent=2))
    return report

if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--input",type=Path)
    p.add_argument("--output",type=Path,default=Path("demo-output"))
    args=p.parse_args()
    print(json.dumps(run(args.output,args.input)["output"],indent=2))
