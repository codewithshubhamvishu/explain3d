"""One 4K move of one line: drawn pictures -> one small, sharp video file.
Slow movement: every second picture is drawn in 3D, the one between is calculated from its two neighbours.
Fast movement: every picture is drawn. engine.py decides that for each picture by measuring how far things move on the screen."""
import glob, os, re, subprocess, sys, threading, queue

def ffmpeg():
    if os.environ.get("E3D_FFMPEG"): return os.environ["E3D_FFMPEG"]
    import imageio_ffmpeg; return imageio_ffmpeg.get_ffmpeg_exe()

def run(cmd):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, creationflags=(0x08000000 | 0x4000) if os.name == "nt" else 0)
    if r.returncode: raise RuntimeError(r.stdout.decode("utf-8", "replace")[-600:])

def move(base, n, fps):
    """base + 000.jpg ... -> base + move.mp4 with exactly n pictures. The single pictures are deleted when the file is good"""
    out = base + "move.mp4"
    if os.path.isfile(out) and os.path.getsize(out) > 1000: return out
    ff = ffmpeg(); name = lambda i: base + "%03d.jpg" % i; miss = [i for i in range(n) if not os.path.isfile(name(i))]; made = []
    if any(i % 2 == 0 for i in miss): raise RuntimeError("pictures are missing: %s" % miss[:5])
    if miss:
        lst = base + "even.txt"; tmp = base + "mid_%03d.jpg"
        with open(lst, "w", encoding="utf-8") as f: f.write("".join("file '%s'\nduration %.6f\n" % (os.path.basename(name(i)), 2 / fps) for i in range(0, n, 2)))
        run([ff, "-y", "-v", "error", "-f", "concat", "-safe", "0", "-r", str(fps / 2), "-i", lst, "-vf", "setpts=N/(%g*TB),fps=%g,tpad=stop_mode=clone:stop=3,minterpolate=fps=%d:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,select='mod(n\\,2)'" % (fps / 2, fps / 2, fps), "-fps_mode", "passthrough", "-q:v", "1", "-start_number", "0", tmp]); os.remove(lst)
        for j, p in enumerate(sorted(glob.glob(glob.escape(base) + "mid_*.jpg"))):
            i = 2 * j + 1
            if i in miss: os.replace(p, name(i)); made.append(i)
            else: os.remove(p)
        if set(miss) - set(made): raise RuntimeError("smoothing lost pictures: %s" % sorted(set(miss) - set(made))[:5])
    part = base + "move.part.mp4"
    run([ff, "-y", "-v", "error", "-framerate", str(fps), "-start_number", "0", "-i", base.replace("%", "%%") + "%03d.jpg", "-frames:v", str(n), "-vf", "scale=in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p", "-c:v", "libx264", "-preset", "veryfast", "-crf", "13", "-g", str(fps), "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", part])
    os.replace(part, out)
    for i in range(n):
        try: os.remove(name(i))
        except OSError: pass
    return out


class Worker(threading.Thread):
    """makes the files beside the 3D render, so the graphics card never stands still"""
    def __init__(s): super().__init__(daemon=True); s.q = queue.Queue(); s.bad = 0; s.start()
    def run(s):
        while True:
            j = s.q.get()
            if j is None: return
            try: move(*j)
            except Exception as e: s.bad += 1; print("LOG smoothing:", os.path.basename(j[0]), str(e)[-300:], flush=True)
    def end(s): s.q.put(None); s.join()
