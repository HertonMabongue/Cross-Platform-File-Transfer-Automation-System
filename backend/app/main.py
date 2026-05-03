import os
import re
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response

app = FastAPI(title="Android to Mac File Transfer API", version="0.1.0")

# Default destination on macOS for incoming files.
SAVE_DIR = Path(os.path.expanduser("~/Downloads/FromPhone"))
SAVE_DIR.mkdir(parents=True, exist_ok=True)

app.add_middleware(
	CORSMiddleware,
	allow_origins=["*"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)


def sanitize_filename(filename: str) -> str:
	base = Path(filename).name.strip()
	if not base:
		base = "upload.bin"
	return re.sub(r"[^A-Za-z0-9._-]", "_", base)


def build_unique_path(filename: str) -> Path:
	target = SAVE_DIR / filename
	if not target.exists():
		return target

	stem = target.stem
	suffix = target.suffix
	timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
	return SAVE_DIR / f"{stem}_{timestamp}{suffix}"


@app.get("/")
def root() -> dict:
	return {
		"name": "Android to Mac File Transfer API",
		"status": "ok",
		"upload_endpoint": "/upload",
		"saved_to": str(SAVE_DIR),
	}


@app.get("/health")
def health() -> dict:
	return {"status": "ok"}


@app.get("/favicon.ico", include_in_schema=False)
def favicon() -> Response:
	# Browsers request this automatically; return empty response to keep logs clean.
	return Response(status_code=204)


@app.post("/upload")
async def upload_file(
	file: UploadFile = File(...),
	sender: str = Form(default="android"),
	note: str = Form(default=""),
) -> dict:
	clean_name = sanitize_filename(file.filename or "upload.bin")
	target_path = build_unique_path(clean_name)

	size_bytes = 0
	try:
		with target_path.open("wb") as output:
			while True:
				chunk = await file.read(1024 * 1024)
				if not chunk:
					break
				size_bytes += len(chunk)
				output.write(chunk)
	except OSError as exc:
		raise HTTPException(status_code=500, detail=f"Failed to save file: {exc}") from exc
	finally:
		await file.close()

	return {
		"message": "File received",
		"filename": target_path.name,
		"sender": sender,
		"note": note,
		"size_bytes": size_bytes,
		"saved_path": str(target_path),
		"download_url": f"/files/{target_path.name}",
		"received_at_utc": datetime.now(timezone.utc).isoformat(),
	}


@app.get("/files")
def list_files() -> dict:
	files = []
	for path in sorted(SAVE_DIR.iterdir(), key=lambda p: p.stat().st_mtime, reverse=True):
		if path.is_file():
			files.append(
				{
					"filename": path.name,
					"size_bytes": path.stat().st_size,
					"modified_at_utc": datetime.fromtimestamp(
						path.stat().st_mtime, tz=timezone.utc
					).isoformat(),
				}
			)
	return {"count": len(files), "files": files}


@app.get("/files/{filename}")
def get_file(filename: str):
	clean_name = sanitize_filename(filename)
	file_path = SAVE_DIR / clean_name
	if not file_path.exists() or not file_path.is_file():
		raise HTTPException(status_code=404, detail="File not found")
	return FileResponse(path=file_path, filename=file_path.name, media_type="application/octet-stream")