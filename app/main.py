# FastAPI backend: app/main.py
import os
import shutil
import subprocess
import tempfile
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.responses import FileResponse
import uvicorn

app = FastAPI(title="APK Decompiler Prototype")

JADX_IMAGE = "my-jadx-image:latest"   # build ettiğimiz imajın adı
MAX_SIZE_BYTES = 200 * 1024 * 1024    # 200 MB limit
DOCKER_TIMEOUT = 300                  # saniye (5 dk)

@app.post("/upload")
async def upload_apk(background_tasks: BackgroundTasks, apk: UploadFile = File(...)):
    if not apk.filename.lower().endswith(".apk"):
        raise HTTPException(status_code=400, detail="Sadece .apk dosyaları kabul edilir.")
    content = await apk.read()
    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Boş dosya.")
    if len(content) > MAX_SIZE_BYTES:
        raise HTTPException(status_code=413, detail="Dosya çok büyük.")

    workdir = tempfile.mkdtemp(prefix="decomp_")
    try:
        apk_path = os.path.join(workdir, apk.filename)
        with open(apk_path, "wb") as f:
            f.write(content)
        out_dir = os.path.join(workdir, "out")
        os.makedirs(out_dir, exist_ok=True)

        # Güvenlik: container'ı izolasyonda çalıştır, kaynak sınırlandır
        cmd = [
            "docker", "run", "--rm",
            "--network", "none",
            "--memory", "2g",
            "--cpus", "1.0",
            "--pids-limit", "256",
            "--security-opt", "no-new-privileges",
            "-v", f"{workdir}:/work:rw",
            JADX_IMAGE,
            "-d", "/work/out", f"/work/{apk.filename}"
        ]
        try:
            subprocess.run(cmd, check=True, timeout=DOCKER_TIMEOUT)
        except subprocess.CalledProcessError as e:
            raise HTTPException(status_code=500, detail=f"Decompile işlemi başarısız: {e}")
        except subprocess.TimeoutExpired:
            raise HTTPException(status_code=504, detail="Decompile işlemi zaman aşımına uğradı.")

        zip_base = os.path.join(workdir, "result")
        zip_path = shutil.make_archive(zip_base, 'zip', out_dir)

        # Arkaplanda temp klasörü sil
        background_tasks.add_task(shutil.rmtree, workdir, True)

        return FileResponse(zip_path, filename=f"{os.path.splitext(apk.filename)[0]}_source.zip", media_type="application/zip")
    except Exception:
        shutil.rmtree(workdir, ignore_errors=True)
        raise

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000)
