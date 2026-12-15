from fastapi import FastAPI, Query, HTTPException, Request
from fastapi.responses import FileResponse
import ast
import re
import os
from datetime import date
from website.api.recent_data import API_RecentData

app: FastAPI = FastAPI()
ALL_TABLES: list = ["pornhub", "xvideos", "xhamster"]
_ANSI_RE = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")


@app.get("/")
async def read_root():
    return {"Hello": "World"}


@app.get("/data/recent-data/")
async def data_by_date(date_str: str = Query(..., alias="date")):
    "Use for 4 days range data"

    # Verify the user date
    try:
        iso_date: date = date.fromisoformat(date_str)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date")

    # Get Data pornhub
    pornhub_obj: API_RecentData = API_RecentData(site="pornhub", iso_date=iso_date)
    pornhub_most_tags = pornhub_obj.get_most_tags()

    # Get data xvideos
    xvideos_obj: API_RecentData = API_RecentData(site="xvideos", iso_date=iso_date)
    xvideos_most_tags = xvideos_obj.get_most_tags()

    # Get data xhamster
    xhamster_obj: API_RecentData = API_RecentData(site="xhamster", iso_date=iso_date)
    xhamster_most_tags = xhamster_obj.get_most_tags()

    def parse_tags(stdout: str) -> dict:
        clean = _ANSI_RE.sub("", stdout).strip()
        try:
            tags = ast.literal_eval(clean)
            return tags if isinstance(tags, dict) else {}
        except ValueError, SyntaxError:
            return {}

    return {
        "databases": {
            ALL_TABLES[0]: parse_tags(str(pornhub_most_tags)),
            ALL_TABLES[1]: parse_tags(str(xvideos_most_tags)),
            ALL_TABLES[2]: parse_tags(str(xhamster_most_tags)),
        }
    }


@app.post("/data/range/")
async def data_range(request: Request):
    "..."

    payload: dict = await request.json()
    print(payload)
    qa_api: Query_API = Query_API(payload)

    if qa_api.check_api_data_range() is True:
        filename: str = qa_api.export_csv()  # type: ignore
        return {"filename": os.path.basename(filename) if filename else None}

    raise HTTPException(status_code=400, detail="Invalid request")


@app.get("/data/download/")
async def download_csv(file: str = Query(...)) -> FileResponse:
    "..."

    if not re.match(r"^fap_dev_[\d\-]+\.csv$", file):
        raise HTTPException(status_code=400, detail="Invalid file")
    path = f"/tmp/{file}"
    if not os.path.isfile(path):
        raise HTTPException(status_code=404, detail="File not found")

    return FileResponse(path, media_type="text/csv", filename=file)
