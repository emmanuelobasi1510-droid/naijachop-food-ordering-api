# NaijaChop Food Ordering API

NaijaChop uses FastAPI and Pydantic to manage meals and customer orders. Data is stored in memory and resets when the server restarts.

## Run locally

Use Python 3.11 or later. With a virtual environment active, run these commands from the `naijachop/` directory.

```console
python -m pip install -r requirements.txt
python -m uvicorn main:app --reload
```

Open the interactive API documentation at [Swagger UI](http://127.0.0.1:8000/docs).

## Submission

- [Task brief](fast-task.md)
- [Swagger UI screenshots for all 12 endpoints](screenshots/)
