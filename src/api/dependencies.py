from fastapi import HTTPException, Request
def get_query_service(request: Request):
    service = getattr(request.app.state, "query_service", None)

    if service is None:
        raise HTTPException(
            status_code=503,
            detail="Query service is not configured",
        )

    return service