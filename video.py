"""CPU baseline for ranked activity windows and vertical reframing."""
import hashlib
import json
import subprocess
from pathlib import Path
import numpy as np

WIDTH, HEIGHT, FPS = 640, 360, 12
CROP = 202  # even-width source crop, resized to exact 9:16

def command(args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)

def decode(path):
    raw=command(["ffmpeg","-v","error","-threads","1","-i",str(path),"-t","30",
        "-vf",f"fps={FPS},scale={WIDTH}:{HEIGHT}:force_original_aspect_ratio=decrease,pad={WIDTH}:{HEIGHT}:(ow-iw)/2:(oh-ih)/2",
        "-an","-threads","1","-f","rawvideo","-pix_fmt","rgb24","pipe:1"],
        stdout=subprocess.PIPE).stdout
    frames=np.frombuffer(raw,dtype=np.uint8).reshape(-1,HEIGHT,WIDTH,3)
    if len(frames)<2:
        raise ValueError("Need at least two decoded frames")
    return frames

def analyze(frames):
    """Track changed pixels between sampled frames, not object identity."""
    scores, centers = [0.0], [WIDTH/2]
    for previous,current in zip(frames[:-1],frames[1:]):
        diff=np.abs(current.astype(np.int16)-previous.astype(np.int16)).mean(axis=2)
        mask=diff>24
        _,xs=np.nonzero(mask)
        scores.append(float(mask.mean()))
        target=float(xs.mean()) if len(xs) else centers[-1]
        centers.append(0.55*centers[-1]+0.45*target)
    return scores,centers

def rank_windows(scores, seconds=2, top=3):
    size=min(len(scores),seconds*FPS)
    if size<1:
        raise ValueError("No frames")
    windows=[]
    for start in range(0,len(scores)-size+1,max(1,FPS//2)):
        windows.append(dict(start_frame=start,end_frame=start+size,
                            start_seconds=round(start/FPS,3),end_seconds=round((start+size)/FPS,3),
                            score=round(float(np.mean(scores[start:start+size])),6)))
    ranked=[]
    for item in sorted(windows,key=lambda w:-w["score"]):
        if all(item["end_frame"]<=x["start_frame"] or item["start_frame"]>=x["end_frame"] for x in ranked):
            ranked.append(item)
        if len(ranked)==top:break
    return ranked

def crop_left(center):
    return max(0,min(WIDTH-CROP,round(center-CROP/2)))

def encode(frames,path,w,h,scale=None):
    args=["ffmpeg","-y","-v","error","-f","rawvideo","-pixel_format","rgb24",
          "-video_size",f"{w}x{h}","-framerate",str(FPS),"-i","pipe:0","-an"]
    if scale:args+=["-vf",f"scale={scale}:flags=lanczos"]
    args+=["-threads","2","-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(path)]
    command(args,input=b"".join(f.tobytes() for f in frames))

def render(frames,centers,window,path):
    start,end=window["start_frame"],window["end_frame"]
    crops=[frames[i,:,crop_left(centers[i]):crop_left(centers[i])+CROP,:] for i in range(start,end)]
    encode(crops,path,CROP,HEIGHT,"360:640")

def verify(path):
    data=json.loads(command(["ffprobe","-v","error","-select_streams","v:0",
        "-show_entries","stream=width,height,codec_name,duration","-of","json",str(path)],
        stdout=subprocess.PIPE).stdout)
    stream=data["streams"][0]
    if (stream["width"],stream["height"],stream["codec_name"])!=(360,640,"h264"):
        raise ValueError("Unexpected delivery format")
    command(["ffmpeg","-v","error","-xerror","-i",str(path),"-f","null","-"])
    return dict(stream,full_decode=True,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
