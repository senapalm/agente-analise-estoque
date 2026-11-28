import httpx
import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, JSONResponse


URL_AGENTE = "http://127.0.0.1:8001"
app = FastAPI(title="Chat de estoque", docs_url=None, redoc_url=None)


@app.get("/", response_class=HTMLResponse)
def abrir_chat() -> str:
    return PAGINA


@app.get("/status")
async def status_agente() -> dict[str, bool]:
    try:
        async with httpx.AsyncClient(timeout=2, trust_env=False) as cliente:
            resposta = await cliente.get(f"{URL_AGENTE}/openapi.json")
        if not resposta.is_success:
            return {"online": False}
        esquema = resposta.json()
        rotas = esquema.get("paths") if isinstance(esquema, dict) else None
        return {"online": isinstance(rotas, dict) and "/consultar" in rotas}
    except (httpx.RequestError, ValueError):
        return {"online": False}


@app.post("/mensagens")
async def enviar_mensagem(requisicao: Request) -> JSONResponse:
    try:
        entrada = await requisicao.json()
    except ValueError as erro:
        raise HTTPException(400, "Envie um corpo JSON válido.") from erro

    try:
        async with httpx.AsyncClient(timeout=65, trust_env=False) as cliente:
            resposta = await cliente.post(f"{URL_AGENTE}/consultar", json=entrada)
        return JSONResponse(resposta.json(), status_code=resposta.status_code)
    except httpx.TimeoutException as erro:
        raise HTTPException(504, "O agente demorou para responder. Tente novamente.") from erro
    except httpx.RequestError as erro:
        raise HTTPException(503, "A API do agente está indisponível.") from erro
    except ValueError as erro:
        raise HTTPException(502, "A API devolveu uma resposta inválida.") from erro


PAGINA = """<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Agente de estoque</title>
<style>
  :root { color-scheme: dark; font-family: system-ui, sans-serif; color: #ebf3f0;
          background: #101917; --line: #31433f; --accent: #a4ebc9; }
  * { box-sizing: border-box; }
  body { margin: 0; }
  main { width: min(100% - 2rem, 52rem); margin: 2rem auto; }
  header { display: flex; justify-content: space-between; gap: 1rem;
           align-items: center; flex-wrap: wrap; margin-bottom: 1rem; }
  h1 { margin: 0; font-size: clamp(1.5rem, 4vw, 2.25rem); letter-spacing: -.04em; }
  .status { display: inline-flex; align-items: center; gap: .5rem; font-size: .9rem; }
  .luz { width: .8rem; height: .8rem; border-radius: 50%; background: #aabbb6; }
  .online .luz { background: #56e9a0; box-shadow: 0 0 .65rem #56e9a088; }
  .offline .luz { background: #ff777e; box-shadow: 0 0 .65rem #ff777e88; }
  .painel { background: #182522; border: 1px solid var(--line); border-radius: 1.25rem;
            overflow: hidden; }
  #historico { min-height: 15rem; height: 55vh; max-height: 42rem; overflow-y: auto;
              padding: clamp(.9rem, 3vw, 1.6rem); display: flex;
              flex-direction: column; gap: 1rem; }
  .mensagem { align-self: flex-start; max-width: 90%; padding: .85rem 1rem;
              background: #243630; border-radius: 1rem; overflow-wrap: anywhere; }
  .usuario { align-self: flex-end; background: #c0efd7; color: #122a22; }
  .autor { display: block; font-size: .85rem; font-weight: 700; margin-bottom: .25rem; }
  .texto { margin: 0; line-height: 1.5; white-space: pre-wrap; }
  form { display: flex; align-items: end; gap: .75rem; padding: 1rem;
         border-top: 1px solid var(--line); }
  label { display: block; font-size: .9rem; margin-bottom: .35rem; }
  .campo { flex: 1; min-width: 0; }
  textarea { width: 100%; min-height: 3rem; padding: .65rem .75rem; resize: vertical;
             border: 1px solid #596e67; border-radius: .7rem; background: #101917; }
  textarea, button { font: inherit; }
  button { padding: .7rem 1rem; color: #122a22; background: var(--accent);
           border: 0; border-radius: .7rem; font-weight: 700; cursor: pointer; }
  button:disabled { opacity: .55; cursor: default; }
  :focus-visible { outline: 2px solid #86dfef; outline-offset: 3px; }
</style>
</head>
<body>
<main>
  <header>
    <h1>Agente de estoque</h1>
    <span id="status" class="status" role="status">
      <span class="luz" aria-hidden="true"></span><span id="situacao">Verificando API do agente…</span>
    </span>
  </header>
  <section class="painel" aria-label="Chat de estoque">
    <div id="historico" role="log" aria-label="Conversa">
      <div class="mensagem">
        <span class="autor">Agente</span>
        <p class="texto">Consulte um produto pelo código, como PRD-001, ou pergunte sobre as regras de estoque.</p>
      </div>
    </div>
    <form id="chat">
      <div class="campo">
        <label for="pergunta">Sua pergunta</label>
        <textarea id="pergunta" rows="1" maxlength="1000" required></textarea>
      </div>
      <button id="enviar" type="submit" disabled>Enviar</button>
    </form>
  </section>
</main>
<script>
  const statusApi = document.querySelector('#status');
  const situacao = document.querySelector('#situacao');
  const historico = document.querySelector('#historico');
  const chat = document.querySelector('#chat');
  const pergunta = document.querySelector('#pergunta');
  const enviar = document.querySelector('#enviar');
  let online = false;
  let enviando = false;

  function atualizarBotao() {
    enviar.disabled = !online || enviando || !pergunta.value.trim();
    enviar.textContent = enviando ? 'Enviando…' : 'Enviar';
  }

  async function verificarApi() {
    try {
      const resposta = await fetch('/status', { cache: 'no-store' });
      online = resposta.ok && (await resposta.json()).online === true;
    } catch {
      online = false;
    }
    statusApi.classList.toggle('online', online);
    statusApi.classList.toggle('offline', !online);
    const texto = online ? 'API do agente online' : 'API do agente offline';
    if (situacao.textContent !== texto) situacao.textContent = texto;
    atualizarBotao();
  }

  function mensagem(autor, texto, usuario = false) {
    const item = document.createElement('div');
    item.className = usuario ? 'mensagem usuario' : 'mensagem';
    const nome = document.createElement('span');
    nome.className = 'autor';
    nome.textContent = autor;
    const conteudo = document.createElement('p');
    conteudo.className = 'texto';
    conteudo.textContent = texto;
    item.append(nome, conteudo);
    historico.append(item);
    historico.scrollTop = historico.scrollHeight;
  }

  pergunta.addEventListener('input', atualizarBotao);
  chat.addEventListener('submit', async (evento) => {
    evento.preventDefault();
    const texto = pergunta.value.trim();
    if (!texto || !online || enviando) return;
    enviando = true;
    mensagem('Você', texto, true);
    pergunta.value = '';
    atualizarBotao();
    try {
      const resposta = await fetch('/mensagens', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ pergunta: texto }),
      });
      const dados = await resposta.json();
      if (!resposta.ok) {
        const detalhe = typeof dados.detail === 'string' ? dados.detail : 'Confira a pergunta e tente novamente.';
        throw new Error(detalhe);
      }
      mensagem('Agente', dados.resposta);
    } catch (erro) {
      mensagem('Erro', erro.message);
      if (!pergunta.value) pergunta.value = texto;
      await verificarApi();
    } finally {
      enviando = false;
      atualizarBotao();
      pergunta.focus();
    }
  });

  verificarApi();
  setInterval(verificarApi, 5000);
</script>
</body>
</html>
"""


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8002)
