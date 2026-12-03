from fastapi import FastAPI
 
app = FastAPI(title="Asistente de soporte", version="0.1.0")
 
 
@app.get("/salud")
def salud():
	return {"estado": "salud"}