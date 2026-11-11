import io

def make_docx(text: str) -> bytes:
    from docx import Document
    doc = Document()
    doc.add_paragraph(text)
    doc.add_table(rows=1, cols=1).cell(0, 0).text = "Kubernetes"
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()

def make_pdf(text: str) -> bytes:
    from pypdf import PdfWriter
    from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
    writer = PdfWriter()
    page = writer.add_blank_page(300, 200)
    font = DictionaryObject({NameObject("/Type"): NameObject("/Font"), NameObject("/Subtype"): NameObject("/Type1"),
                             NameObject("/BaseFont"): NameObject("/Helvetica")})
    page[NameObject("/Resources")] = DictionaryObject({NameObject("/Font"): DictionaryObject({NameObject("/F1"): font})})
    stream = DecodedStreamObject()
    stream.set_data(f"BT /F1 12 Tf 10 100 Td ({text}) Tj ET".encode())
    page.replace_contents(stream)
    buf = io.BytesIO()
    writer.write(buf)
    return buf.getvalue()

def test_cv_upload_docx_and_pdf_detect_technologies():
    from fastapi.testclient import TestClient
    from app.main import app
    docx_type = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    with TestClient(app) as client:
        before = client.get("/api/v1/profile").json()["technologies"]
        r = client.post("/api/v1/profile/cv", files={"file": ("cv.docx", make_docx("Dev Python, Django e Docker"), docx_type)})
        assert r.status_code == 200
        assert {"python", "django", "docker", "kubernetes"} <= set(r.json()["detected"]) and r.json()["chars"] > 0
        r = client.post("/api/v1/profile/cv", files={"file": ("cv.pdf", make_pdf("Senior React e Laravel"), "application/pdf")})
        assert r.status_code == 200 and {"react", "laravel"} <= set(r.json()["detected"])
        profile = client.get("/api/v1/profile").json()
        assert profile["cv_chars"] > 0 and "cv_text" not in profile
        assert profile["technologies"] == before  # sugestões não entram no perfil sem confirmação

def test_cv_upload_rejects_wrong_type_and_big_file():
    from fastapi.testclient import TestClient
    from app.main import app
    with TestClient(app) as client:
        assert client.post("/api/v1/profile/cv", files={"file": ("cv.txt", b"python", "text/plain")}).status_code == 422
        assert client.post("/api/v1/profile/cv", files={"file": ("cv.pdf", b"PK\x03\x04", "application/pdf")}).status_code == 422
        assert client.post("/api/v1/profile/cv", files={"file": ("cv.pdf", b"%PDF corrompido", "application/pdf")}).status_code == 422
        big = b"%PDF" + b"0" * (5 * 1024 * 1024)
        assert client.post("/api/v1/profile/cv", files={"file": ("cv.pdf", big, "application/pdf")}).status_code == 413
