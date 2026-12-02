from fastapi import FastAPI
from routers import router

# Cria a aplicação FastAPI que será carregada pelo Uvicorn.
app = FastAPI()

# Registra na aplicação os endpoints definidos no modulo routers.
app.include_router(router=router)

# Endpoint simples para verificar se a aplicação esta respondendo.
@app.get('/health')
def health_check():
    return {"status": "ok"}

