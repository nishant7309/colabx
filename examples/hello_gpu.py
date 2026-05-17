import subprocess

print("hello from colabx")
result = subprocess.run(["nvidia-smi"], text=True, capture_output=True)
if result.returncode == 0:
    print(result.stdout)
else:
    print("nvidia-smi unavailable; this runtime does not currently have a GPU")
