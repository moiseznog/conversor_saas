from fastapi import FastAPI, UploadFile, File, Form
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request
import pandas as pd
import os
import uuid

app = FastAPI()

# Pastas de arquivos temporários
UPLOAD_DIR = "temp/"
os.makedirs(UPLOAD_DIR, exist_ok=True)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/converter")
async def converter(
    request: Request,
    arquivo: UploadFile = File(...),
    tipo: str = Form(...)
):
    temp_name = UPLOAD_DIR + str(uuid.uuid4()) + "_" + arquivo.filename

    with open(temp_name, "wb") as f:
        f.write(await arquivo.read())

    output_file = ""

    if tipo == "csv_excel":
        df = pd.read_csv(temp_name)
        output_file = temp_name.replace(".csv", ".xlsx")
        df.to_excel(output_file, index=False)

    elif tipo == "excel_csv":
        df = pd.read_excel(temp_name)
        output_file = temp_name.replace(".xlsx", ".csv")
        df.to_csv(output_file, index=False)

    elif tipo == "excel_pdf":
        df = pd.read_excel(temp_name)
        html_temp = temp_name.replace(".xlsx", ".html")
        df.to_html(html_temp)

        output_file = temp_name.replace(".xlsx", ".pdf")

        import pdfkit
        pdfkit.from_file(html_temp, output_file)

    elif tipo == "json_csv":
        df = pd.read_json(temp_name)
        output_file = temp_name.replace(".json", ".csv")
        df.to_csv(output_file, index=False)

    return FileResponse(
        output_file,
        media_type="application/octet-stream",
        filename=os.path.basename(output_file),
    )
