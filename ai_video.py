"""AI clip (needs a T4 GPU). Run: python ai_video.py "a blocky boy walks in a town" """
import sys, time, os
import torch
from diffusers import WanPipeline, AutoencoderKLWan, UniPCMultistepScheduler
from diffusers.utils import export_to_video

scene = sys.argv[1]
M = "Wan-AI/Wan2.1-T2V-1.3B-Diffusers"
vae = AutoencoderKLWan.from_pretrained(M, subfolder="vae", torch_dtype=torch.float32)
pipe = WanPipeline.from_pretrained(M, vae=vae, torch_dtype=torch.float16)
pipe.scheduler = UniPCMultistepScheduler.from_config(pipe.scheduler.config, flow_shift=3.0)
pipe.enable_model_cpu_offload()
frames = pipe(prompt="3D blocky toy-like world, bright colors. " + scene,
              negative_prompt="blurry, distorted, text, watermark",
              height=832, width=480, num_frames=49, num_inference_steps=30,
              guidance_scale=5.0).frames[0]
os.makedirs("clips", exist_ok=True)
path = f"clips/ai_{int(time.time())}.mp4"
export_to_video(frames, path, fps=16)
print("Done:", path)
