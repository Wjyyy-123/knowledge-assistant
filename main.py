from io import BytesIO
from pathlib import Path

from docx import Document
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pypdf import PdfReader

from review import analyze

app = FastAPI(title="Knowledge Assistant")
web = Path(__file__).parent / "web"
app.mount("/static", StaticFiles(directory=web), name="static")


@app.get("/")
def index():
    return FileResponse(web / "index.html")


def read_input(text: str, upload: UploadFile | None, label: str) -> str:
    if upload and upload.filename:
        data = upload.file.read(5_000_001)
        if len(data) > 5_000_000:
            raise HTTPException(413, f"{label}文件请控制在 5 MB 以内。")
        suffix = Path(upload.filename).suffix.lower()
        if suffix not in {".txt", ".md", ".pdf", ".docx"}:
            raise HTTPException(422, "支持 TXT、Markdown、PDF 和 DOCX 文件。")
        try:
            if suffix == ".pdf":
                text = "\n".join(page.extract_text() for page in PdfReader(BytesIO(data)).pages)
            elif suffix == ".docx":
                doc = Document(BytesIO(data))
                lines = [p.text for p in doc.paragraphs]
                for table in doc.tables:
                    lines.extend(" ".join(cell.text for cell in row.cells) for row in table.rows)
                text = "\n".join(lines)
            else:
                text = data.decode("utf-8-sig")
        except Exception as exc:
            raise HTTPException(422, f"{label}读取失败，请复制原文粘贴到输入框。") from exc
    if not text.strip():
        raise HTTPException(422, f"未读到{label}文字，请粘贴文本或上传可选中文字的文件。")
    if len(text) > 50000:
        raise HTTPException(422, f"{label}请控制在 5 万字以内。")
    return text.strip()


@app.post("/api/review")
def review(job: str = Form(""), resume: str = Form(""),
           job_file: UploadFile | None = File(None), resume_file: UploadFile | None = File(None)):
    requirements = read_input(job, job_file, "岗位描述")
    experience = read_input(resume, resume_file, "简历")
    return analyze(requirements, experience)
