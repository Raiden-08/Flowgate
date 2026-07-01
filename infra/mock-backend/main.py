from fastapi import FastAPI

app = FastAPI()


@app.api_route(
    "/{path:path}",
    methods=[
        "GET",
        "POST",
        "PUT",
        "PATCH",
        "DELETE",
    ],
)
async def catch_all(path: str):

    return {

        "status": "success",

        "destination_reached": "/" + path,

    }