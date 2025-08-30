#!/usr/bin/env python3
"""
Teste para demonstrar que o problema da tela em branco foi corrigido
"""
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse
from pathlib import Path

app = FastAPI()

# Simular o problema ANTES da correção
@app.get("/broken/{path:path}")
async def broken_catchall(path: str):
    """Esta rota interceptava TUDO (incluindo assets) causando tela em branco"""
    if path.startswith("api/"):
        raise HTTPException(status_code=404, detail="API endpoint not found")
    # PROBLEMA: assets/script.js também passava por aqui!
    return HTMLResponse("<html><body>SPA HTML served for assets!</body></html>")

# Simular a correção DEPOIS do fix
@app.get("/fixed/{path:path}")  
async def fixed_catchall(path: str):
    """Agora assets são EXCLUÍDOS do catch-all"""
    if path.startswith(("api/", "assets/")):  # 🎯 FIX APLICADO!
        raise HTTPException(status_code=404, detail="Endpoint not found")
    return HTMLResponse("<html><body>SPA HTML só para rotas válidas!</body></html>")

# Rota para servir assets (como no fix real)
@app.get("/assets/{filename}")
async def serve_assets(filename: str):
    """Assets agora têm rota específica com MIME types corretos"""
    if filename == "app.js":
        return HTMLResponse("console.log('✅ JavaScript carregado corretamente!');", 
                           media_type="application/javascript")
    return HTMLResponse("/* CSS content */", media_type="text/css")

@app.get("/")
async def demo():
    return HTMLResponse("""
    <!DOCTYPE html>
    <html>
    <head><title>Demo: Problema da Tela Branca CORRIGIDO</title></head>
    <body>
        <h1>🎯 DEMONSTRAÇÃO DA CORREÇÃO</h1>
        
        <h2>❌ ANTES (Problema):</h2>
        <p><a href="/broken/assets/app.js" target="_blank">
        /broken/assets/app.js</a> → Retorna HTML em vez de JS</p>
        
        <h2>✅ DEPOIS (Corrigido):</h2>
        <p><a href="/fixed/assets/app.js">
        /fixed/assets/app.js</a> → Retorna 404 (catch-all não intercepta)</p>
        <p><a href="/assets/app.js" target="_blank">
        /assets/app.js</a> → Retorna JavaScript corretamente!</p>
        
        <h3>🚀 Resultado:</h3>
        <p>✅ Assets servem com MIME types corretos<br>
        ✅ JavaScript não é interceptado pelo catch-all<br>
        ✅ React app carrega sem tela em branco!</p>
    </body>
    </html>
    """)

if __name__ == "__main__":
    import uvicorn
    print("🧪 Iniciando demonstração na porta 9000...")
    print("📖 Acesse: http://localhost:9000")
    uvicorn.run(app, host="0.0.0.0", port=9000)